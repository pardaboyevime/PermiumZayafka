import asyncio
import re
import os
from datetime import datetime
from pyrogram import Client, filters
from database.database import get_database
from config import API_ID, API_HASH

class PaymentMonitor:
    def __init__(self, bot=None):
        self.db = get_database()
        self.clients = {}
        self.bot = bot
        
    async def start_monitoring(self):
        try:
            payment_checkers = self.db.get_all_payment_checkers()
            
            if not payment_checkers:
                print("❌ Database'da to'lov tekshiruvchi session topilmadi!")
                return
            
            for checker in payment_checkers:
                if checker.is_active:
                    try:
                        session_path = f"{checker.session_path}"
                        if not os.path.exists(session_path):
                            print(f"⚠️ Session fayl topilmadi: {session_path}")
                            continue
                        path = session_path.replace("sessions/", "").replace('.session', '')
                        client = Client(path, workdir="sessions")
                        await client.start()
                        self.clients[path] = client
                        print(f"✅ Session {path} ishga tushdi (Telefon: {checker.phone_number})")
                        
                        @client.on_message(filters.chat("@HUMOcardbot"))
                        async def handle_humo_message(client, message):
                            print(f"HUMO xabari keldi (Session: {checker.session_path})")
                            await self.process_humo_message(message)
                            
                    except Exception as e:
                        print(f"❌ Session {checker.session_path} ishga tushirishda xatolik: {e}")
                        continue
            
            if not self.clients:
                print("❌ Hech qanday session ishga tushirilmadi!")
            else:
                print(f"✅ {len(self.clients)} ta session muvaffaqiyatli ishga tushdi")
                
        except Exception as e:
            print(f"❌ Monitoring boshlashda xatolik: {e}")
    
    async def process_humo_message(self, message):
        try:
            text = message.text
            print(text)
            if "🎉 To'ldirish" in text and "UZS" in text:
                payment_data = self.parse_humo_payment(text)
                
                if payment_data:
                    await self.process_payment(payment_data)
                    
        except Exception as e:
            print(f"HUMO xabar qayta ishlashda xatolik: {e}")
    
    def parse_humo_payment(self, text):
        try:
            lines = text.split('\n')
            
            amount_match = re.search(r'➕\s*([\d.,]+)\s*UZS', text)
            card_match = re.search(r'💳\s*([^*]+)\*(\d+)', text)
            time_match = re.search(r'🕓\s*(\d{2}:\d{2})\s*(\d{2}\.\d{2}\.\d{4})', text)
            balance_match = re.search(r'💰\s*([\d.,]+)\s*UZS', text)
            
            if amount_match and card_match and time_match:
                amount_str = amount_match.group(1).replace(',', '').replace('.', '')
                amount = float(amount_str) / 100
                
                card_type = card_match.group(1).strip()
                card_number = card_match.group(2)
                
                time_str = f"{time_match.group(2)} {time_match.group(1)}"
                payment_time = datetime.strptime(time_str, "%d.%m.%Y %H:%M")
                
                balance_str = balance_match.group(1).replace(',', '').replace('.', '') if balance_match else "0"
                balance = float(balance_str) / 100
                
                return {
                    'amount': amount,
                    'card_type': card_type,
                    'card_number': card_number,
                    'payment_time': payment_time,
                    'balance': balance,
                    'raw_text': text
                }
                
        except Exception as e:
            print(f"HUMO xabar parse qilishda xatolik: {e}")
        
        return None
    
    async def process_payment(self, payment_data):
        try:
            pending_transactions = self.db.get_pending_humo_transactions()
            
            for transaction in pending_transactions:
                if transaction.status == 'pending' and self.match_payment_to_transaction(payment_data, transaction):
                    await self.complete_transaction(transaction, payment_data)
                    break
                    
        except Exception as e:
            print(f"To'lov qayta ishlashda xatolik: {e}")
    
    def match_payment_to_transaction(self, payment_data, transaction):
        try:
            expected_amount = transaction.amount_uzs + transaction.random_amount
            
            if abs(payment_data['amount'] - expected_amount) < 0.01:
                return True
                
        except Exception as e:
            print(f"To'lov moslashtirishda xatolik: {e}")
        
        return False
    
    async def complete_transaction(self, transaction, payment_data):
        try:
            self.db.update_payment_transaction_status(transaction.id, 'completed')
            current_balance = self.db.get_user_balance(transaction.user_id, 'UZS')
            new_balance = current_balance + transaction.amount_uzs
            self.db.update_user_balance(transaction.user_id, 'UZS', new_balance)
            
            user = self.db.get_user(transaction.user_id)
            if user:
                from locales.translations import get_text
                from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
                
                success_text = (
                    f"✅ <b>{get_text('payment_successful', user.user_id)}</b>\n\n"
                    f"💰 {get_text('payment_amount', user.user_id)}: {transaction.amount_uzs} so'm\n"
                    f"💳 {get_text('card_number', user.user_id)}: {payment_data['card_type']}*{payment_data['card_number']}\n"
                    f"🕓 {get_text('payment_time', user.user_id)}: {payment_data['payment_time'].strftime('%H:%M %d.%m.%Y')}\n"
                    f"🆔 {get_text('payment_id', user.user_id)}: {transaction.id}"
                )
                
                keyboard = InlineKeyboardMarkup(
                    inline_keyboard=[
                        [
                            InlineKeyboardButton(
                                text=get_text("back_to_main", user.user_id),
                                callback_data="back_to_main"
                            )
                        ]
                    ]
                )
                
                if self.bot:
                    try:
                        await self.bot.send_message(
                            chat_id=user.user_id,
                            text=success_text,
                            parse_mode="HTML",
                            reply_markup=keyboard
                        )
                    except Exception as e:
                        print(f"Bot orqali xabar yuborishda xatolik: {e}")
                else:
                    print("Bot instance mavjud emas, xabar yuborilmadi")
                        
        except Exception as e:
            print(f"Tranzaksiya yakunlashda xatolik: {e}")
    
    async def stop_monitoring(self):
        if not self.clients:
            print("ℹ️ Monitoring allaqachon to'xtatilgan")
            return
            
        print(f"🛑 {len(self.clients)} ta session to'xtatilmoqda...")
        
        for session_name, client in self.clients.items():
            try:
                await client.stop()
                print(f"✅ Session {session_name} to'xtatildi")
            except Exception as e:
                print(f"❌ Session {session_name} to'xtatishda xatolik: {e}")
        
        self.clients.clear()
        print("✅ Barcha session'lar to'xtatildi")

payment_monitor = None

def get_payment_monitor(bot=None):
    global payment_monitor
    if payment_monitor is None:
        payment_monitor = PaymentMonitor(bot)
        print("🔄 PaymentMonitor yaratildi")
    return payment_monitor

def restart_payment_monitor(bot=None):
    """Payment monitor'ni qayta ishga tushirish"""
    global payment_monitor
    if payment_monitor:
        print("🔄 Payment monitor qayta ishga tushirilmoqda...")
        asyncio.create_task(payment_monitor.stop_monitoring())
        payment_monitor = None
    
    payment_monitor = PaymentMonitor(bot)
    print("✅ Payment monitor qayta yaratildi")
    return payment_monitor 