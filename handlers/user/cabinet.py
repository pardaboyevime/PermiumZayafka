import random
from aiogram import Router, F
from aiogram.types import CallbackQuery, Message, InlineKeyboardMarkup, InlineKeyboardButton, LabeledPrice
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from locales.translations import get_text
from functions.keyboards import create_main_keyboard, create_cabinet_keyboard, create_payment_keyboard
from database.database import get_database
import asyncio

router = Router()

class PaymentStates(StatesGroup):
    waiting_for_amount = State()
    waiting_for_stars_amount = State()

@router.callback_query(F.data == "cabinet")
async def callback_cabinet(callback: CallbackQuery):
    user_id = callback.from_user.id
    await callback.answer("Kabinetingiz ochildi!")
    
    db = get_database()
    
    user = db.get_user(user_id)
    if not user:
        user = db.add_user(
            user_id=user_id,
            username=callback.from_user.username,
            first_name=callback.from_user.first_name,
            last_name=callback.from_user.last_name,
            language_code=callback.from_user.language_code
        )
    
    balances = db.get_user_all_balances(user_id)
    cabinet_text = get_text("cabinet", user_id, 
                           balance_usd=balances['USD'], 
                           balance_uzs=balances['UZS'], 
                           balance_rub=balances['RUB'])
    
    await callback.message.edit_text(
        cabinet_text, 
        parse_mode="HTML",
        reply_markup=create_cabinet_keyboard(user_id)
    )

@router.callback_query(F.data == "topup_account")
async def callback_topup_account(callback: CallbackQuery):
    user_id = callback.from_user.id
    await callback.answer("Hisob to'ldirish sahifasi ochildi!")
    
    topup_text = get_text("topup_account", user_id)
    await callback.message.edit_text(
        topup_text, 
        parse_mode="HTML",
        reply_markup=create_payment_keyboard(user_id)
    )

@router.callback_query(F.data == "payment_stars")
async def callback_payment_stars(callback: CallbackQuery, state: FSMContext):
    user_id = callback.from_user.id
    await callback.answer("STARS to'lov tizimi tanlandi!")
    
    payment_text = (
        f"⭐️ <b>{get_text('enter_stars_amount', user_id)}</b>\n\n"
        f"⭐️ <b>{get_text('stars_exchange_rate', user_id)}</b>\n\n"
        f"❗️ <b>{get_text('enter_stars_quantity', user_id)}</b>"
    )
    
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=get_text("exchange_rate", user_id),
                    web_app={"url": "https://apify.uz/stars/"}
                )
            ],
            [
                InlineKeyboardButton(
                    text=get_text("cancel", user_id),
                    callback_data="cancel_payment"
                )
            ]
        ]
    )
    
    await callback.message.edit_text(
        payment_text,
        parse_mode="HTML",
        reply_markup=keyboard
    )
    await state.set_state(PaymentStates.waiting_for_stars_amount)

@router.callback_query(F.data == "payment_humo_uzcard")
async def callback_payment_humo_uzcard(callback: CallbackQuery, state: FSMContext):
    user_id = callback.from_user.id
    await callback.answer("HUMO/UzCard to'lov tizimi tanlandi!")
    
    payment_text = f"<b>{get_text('enter_payment_amount', user_id)}</b>\n\n<i>{get_text('min_amount_notice', user_id)}</i>"
    
    await callback.message.edit_text(
        payment_text,
        parse_mode="HTML"
    )
    await state.set_state(PaymentStates.waiting_for_amount)

@router.message(PaymentStates.waiting_for_amount)
async def handle_payment_amount(message: Message, state: FSMContext):
    user_id = message.from_user.id
    
    try:
        amount = float(message.text.strip())
        if amount < 1000:
            await message.answer(
                get_text("invalid_amount", user_id),
                parse_mode="HTML"
            )
            return
        
        db = get_database()
        active_transactions = db.get_user_active_payment_transactions(user_id)
        
        random_amounts = [100, 200, 300, 400, 500, 600, 700, 800, 900]
        
        if active_transactions:
            used_random_amounts = [t.random_amount for t in active_transactions]
            available_amounts = [ra for ra in random_amounts if ra not in used_random_amounts]
            if available_amounts:
                random_amount = random.choice(available_amounts)
            else:
                random_amount = random.choice(random_amounts)
        else:
            random_amount = 100
        
        from config import HUMO_CARD_NUMBER, HUMO_CARD_NAME, HUMO_CARD_BANK
        
        card_number = HUMO_CARD_NUMBER
        card_name = HUMO_CARD_NAME
        card_bank = HUMO_CARD_BANK
        
        payment_transaction = db.add_payment_transaction(
            user_id=user_id,
            payment_method="humo_uzcard",
            amount=amount,
            random_amount=random_amount,
            card_number=card_number,
            card_name=card_name,
            card_bank=card_bank
        )
        
        payment_info_text = (
            f"<b>{get_text('payment_info', user_id)}</b>\n\n"
            f"{get_text('card_number', user_id)}: <b>{card_number}</b>\n"
            f"{get_text('card_owner', user_id)}: <b>{card_name}</b>\n"
            f"{get_text('bank', user_id)}: <b>{card_bank}</b>\n"
            f"{get_text('payment_amount', user_id)}: {amount + random_amount} so'm\n\n"
            f"{get_text('payment_warning', user_id, random_amount=random_amount)}"
        )
        
        keyboard = InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(
                        text=get_text("back_to_main", user_id),
                        callback_data="back_to_main"
                    )
                ]
            ]
        )
        
        await message.answer(
            payment_info_text,
            parse_mode="HTML",
            reply_markup=keyboard
        )
        
        asyncio.create_task(cancel_transaction_after_delay(payment_transaction.id, 300))
        await state.clear()
        
    except ValueError:
        await message.answer(
            get_text("invalid_amount", user_id),
            parse_mode="HTML"
        )

@router.message(PaymentStates.waiting_for_stars_amount)
async def handle_stars_amount(message: Message, state: FSMContext):
    user_id = message.from_user.id
    
    try:
        stars_amount = int(message.text.strip())
        if stars_amount <= 0:
            await message.answer(
                get_text("invalid_stars_amount", user_id),
                parse_mode="HTML"
            )
            return
        
        db = get_database()
        stars_price = db.get_stars_price()
        price_per_star = stars_price.price_per_star if stars_price else 1.0
        
        label = f"⭐️ {stars_amount} STARS"
        amount = int(stars_amount * price_per_star)
        
        await message.bot.send_invoice(
            chat_id=message.chat.id,
            title=label,
            description=f"To buy {label}",
            payload=f"buy_stars_{stars_amount}",
            provider_token="",
            currency="XTR",
            prices=[LabeledPrice(label=label, amount=amount)],
            start_parameter="stars_shop"
        )
        await state.clear()
        
    except ValueError:
        await message.answer(
            get_text("invalid_stars_amount", user_id),
            parse_mode="HTML"
        )



@router.callback_query(F.data == "cancel_payment")
async def callback_cancel_payment(callback: CallbackQuery, state: FSMContext):
    user_id = callback.from_user.id
    await callback.answer("To'lov bekor qilindi!")
    
    await callback.message.edit_text(
        get_text("payment_cancelled", user_id),
        parse_mode="HTML",
        reply_markup=create_main_keyboard(user_id)
    )
    await state.clear()

@router.pre_checkout_query()
async def process_pre_checkout(pre_checkout_query):
    await pre_checkout_query.answer(ok=True)

@router.message(F.successful_payment)
async def process_successful_payment(message: Message):
    user_id = message.from_user.id
    
    payment_info = message.successful_payment
    payload = payment_info.invoice_payload
    
    if payload.startswith("buy_stars_"):
        stars_amount = int(payload.split("_")[2])
        
        db = get_database()
        stars_price = db.get_stars_price()
        price_per_star = stars_price.price_per_star if stars_price else 1.0
        
        db.update_user_balance(user_id, stars_amount)
        
        success_text = (
            f"✅ <b>{get_text('payment_successful', user_id)}</b>\n\n"
            f"⭐️ {stars_amount} STARS\n"
            f"💰 Narx: {price_per_star} so'm/STAR\n"
            f"🆔 ID: {payment_info.telegram_payment_charge_id}"
        )
        
        await message.answer(
            success_text,
            parse_mode="HTML",
            reply_markup=create_main_keyboard(user_id)
        )
    else:
        await message.answer(
            get_text("payment_failed", user_id),
            parse_mode="HTML",
            reply_markup=create_main_keyboard(user_id)
        )

@router.callback_query(F.data == "back_to_main")
async def callback_back_to_main(callback: CallbackQuery):
    user_id = callback.from_user.id
    await callback.answer(get_text("back_to_main_success", user_id))
    
    await callback.message.edit_text(
        get_text("start", user_id),
        parse_mode="HTML",
        reply_markup=create_main_keyboard(user_id)
    )

async def cancel_transaction_after_delay(transaction_id: int, delay_seconds: int):
    await asyncio.sleep(delay_seconds)
    
    try:
        db = get_database()
        transaction = db.get_payment_transaction(transaction_id)
        
        if transaction and transaction.status == 'pending':
            db.update_payment_transaction_status(transaction_id, 'expired')
            
            user = db.get_user(transaction.user_id)
            user_language = user.language_code if user else 'uz'
            
            expired_text = (
                f"{get_text('payment_expired', transaction.user_id)}\n\n"
                f"{get_text('payment_expired_amount', transaction.user_id).format(transaction.amount_uzs)}\n"
                f"{get_text('payment_expired_id', transaction.user_id).format(transaction_id)}\n\n"
                f"{get_text('payment_expired_message', transaction.user_id)}"
            )
            
            keyboard = InlineKeyboardMarkup(
                inline_keyboard=[
                    [
                        InlineKeyboardButton(
                            text=get_text("back_to_main", transaction.user_id),
                            callback_data="back_to_main"
                        )
                    ]
                ]
            )
            
            try:
                from aiogram import Bot
                from config import BOT_TOKEN
                bot = Bot(token=BOT_TOKEN)
                await bot.send_message(
                    chat_id=transaction.user_id,
                    text=expired_text,
                    parse_mode="HTML",
                    reply_markup=keyboard
                )
                await bot.session.close()
            except:
                pass
                
    except Exception as e:
        print(f"Transaction cancel qilishda xatolik: {e}")

 