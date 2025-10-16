from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from pyrogram.types import User as PyrogramUser
from pyrogram import Client
from config import ADMIN_ID, API_ID, API_HASH
from functions.keyboards import create_session_management_keyboard, create_admin_keyboard
from functions.login import Login
from .states import AdminState
import re
import time, datetime
import os
import asyncio

router = Router()

def generate_session_name() -> str:
    timestamp = int(time.time())
    session_name = f"sessions/session_{timestamp}"
    return session_name

def get_available_session_name() -> str:
    base_name = generate_session_name()
    counter = 1
    
    while os.path.exists(f"sessions/{base_name}.session"):
        base_name = f"sessions/session_{int(time.time())}_{counter}"
        counter += 1
    
    return base_name

@router.callback_query(F.data == "add_account")
async def callback_add_account(callback: CallbackQuery, state: FSMContext):
    if callback.from_user.id != ADMIN_ID:
        return
    
    user_id = callback.from_user.id
    await callback.answer("Akkaunt qo'shish sahifasi ochildi!")
    
    await state.set_state(AdminState.waiting_for_phone)
    
    add_account_text = (
        "<b>📱 Yangi Akkaunt Qo'shish</b>\n\n"
        "📞 <b>Telefon raqamingizni yuboring:</b>\n<code>+998901234567</code>\n\n"
        "⚠️ <i>Iltimos, xalqaro formatda yuboring</i>"
    )
    
    await callback.message.edit_text(
        add_account_text,
        parse_mode="HTML",
        reply_markup=create_admin_keyboard(user_id)
    )

@router.callback_query(F.data == "view_accounts")
async def callback_view_accounts(callback: CallbackQuery):
    if callback.from_user.id != ADMIN_ID:
        return
    
    user_id = callback.from_user.id
    await callback.answer("Akkauntlar ro'yxati ochildi!")
    
    try:
        from database.database import get_database
        db = get_database()
        
        sessions = db.get_all_pyrogram_sessions()
        
        if not sessions:
            accounts_text = (
                "<b>👥 Mavjud Akkauntlar</b>\n\n"
                "❌ <i>Hali hech qanday akkaunt qo'shilmagan</i>"
            )
        else:
            accounts_text = "<b>👥 Mavjud Akkauntlar</b>\n\n"
            
            for session in sessions:
                status = "🟢" if session.is_active else "🔴"
                accounts_text += f"""<b>📱 Session:</b> <code>{session.session_path}</code>\n"""
                accounts_text += f"""<b>📞 Telefon:</b> <code>{session.phone_number}</code>\n"""
                accounts_text += f"""{status} | <b>⏳</b> {session.created_at.strftime('%d.%m.%Y %H:%M')}\n"""
                accounts_text += f"""<b>🆔 ID:</b> <code>{session.id}</code>\n"""
                accounts_text += f"""<b>⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯</b>\n\n"""
            accounts_text += f"\n<b>💡 Jami:</b> <b>{len(sessions)}</b> ta akkaunt"
        
        await callback.message.edit_text(
            accounts_text,
            parse_mode="HTML",
            reply_markup=create_session_management_keyboard()
        )
        
    except Exception as e:
        await callback.message.edit_text(
            f"❌ Xatolik: {str(e)}",
            parse_mode="HTML",
            reply_markup=create_session_management_keyboard()
        )

from database.database import get_database
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import InlineKeyboardButton

@router.callback_query(F.data == "delete_account")
async def callback_delete_account(callback: CallbackQuery, state: FSMContext):
    if callback.from_user.id != ADMIN_ID:
        return
    
    try:
        db = get_database()
        sessions = db.get_all_pyrogram_sessions()
        
        if not sessions:
            await callback.answer("❌ O'chirish uchun akkaunt topilmadi!")
            return
            
        builder = InlineKeyboardBuilder()
        
        for session in sessions:
            status = "🟢" if session.is_active else "🔴"
            btn_text = f"{status} {session.phone_number}"
            builder.add(InlineKeyboardButton(
                text=btn_text,
                callback_data=f"delete_session_{session.id}"
            ))
            
        builder.adjust(2)  
        builder.row(InlineKeyboardButton(
            text="❌ Bekor qilish",
            callback_data="cancel_delete"
        ))
        
        await callback.message.edit_text(
            "<b>🗑️ O'chirish uchun akkauntni tanlang:</b>\n\n"
            "<i>🔴 - Deaktiv\n"
            "🟢 - Faol</i>",
            parse_mode="HTML",
            reply_markup=builder.as_markup()
        )
        
    except Exception as e:
        await callback.answer(f"Xatolik yuz berdi: {str(e)}", show_alert=True)

@router.message(F.from_user.id == ADMIN_ID, AdminState.waiting_for_phone)
async def handle_phone_input(message: Message, state: FSMContext):
    phone = message.text.strip()
    
    if not re.match(r'^\+[1-9]\d{1,14}$', phone):
        message_text = (
            "<b>❌ Noto'g'ri telefon raqam formati!</b>\n\n"
            "Iltimos, quyidagi formatda yuboring:\n"
            "<code>+998901234567</code>\n\n"
            "<i>Xalqaro formatda bo'lishi shart</i>"
        )
        await message.answer(message_text, parse_mode="HTML")
        return
    
    session_name = get_available_session_name()
    await state.update_data(phone=phone, session_name=session_name)
    
    try:
        login = Login(API_ID, API_HASH, session_name)
        success, phone_code_hash = await login.send_code(phone)
        
        if success:
            await state.update_data(login_instance=login, phone_code_hash=phone_code_hash)
            await state.set_state(AdminState.waiting_for_phone_code)
            
            message_text = (
                "<b>✅ Kod Yuborildi!</b>\n\n"
                "<b>📱 Telefon:</b> <code>{phone}</code>\n\n"
                "<b>🔢 Tasdiqlash kodi yuborildi</b>\n"
                "<i>SMS yoki Telegram xabar orqali kodingizni oling</i>\n\n"
                "<b>🏷️ Session Nomi:</b>\n"
                "<code>{session_name}</code>"
            )
            await message.answer(message_text.format(phone=phone, session_name=session_name), parse_mode="HTML")
        else:
            await message.answer("❌ Kod yuborishda xatolik yuz berdi!")
            await state.clear()
            
    except Exception as e:
        await message.answer(f"❌ Xatolik: {str(e)}")
        await state.clear()

@router.message(F.from_user.id == ADMIN_ID, AdminState.waiting_for_phone_code)
async def handle_phone_code_input(message: Message, state: FSMContext):
    phone_code = message.text.strip()
    
    cleaned_code = ''.join(filter(str.isdigit, phone_code))
    
    if not cleaned_code or len(cleaned_code) != 5:
        message_text = (
            "<b>❌ Noto'g'ri tasdiqlash kodi!</b>\n\n"
            "<b>🔢 Kod 5 ta raqamdan iborat bo'lishi kerak</b>\n"
            "<i>Iltimos, qaytadan urinib ko'ring</i>"
        )
        await message.answer(message_text, parse_mode="HTML")
        return
    
    data = await state.get_data()
    login = data['login_instance']
    phone = data['phone']
    phone_code_hash = data['phone_code_hash']
    
    try:
        result = await login.sign_in(phone, cleaned_code, phone_code_hash)
        
        if result == "2FA_REQUIRED":
            await state.set_state(AdminState.waiting_for_2fa_password)
            message_text = (
                "<b>🔐 2FA Parol Kerak</b>\n\n"
                "🔒 <b>Akkauntingizda 2FA yoqilgan</b>\n\n"
                "🔑 <b>Iltimos, 2FA parolini kiriting:</b>\n"
                "<i>Bu parol sizning hisobingizni himoya qilish uchun ishlatiladi</i>"
            )
            await message.answer(message_text, parse_mode="HTML")
        elif isinstance(result, bool) and result is False:
            message_text = (
                "<b>❌ Xatolik yuz berdi!</b>\n\n"
                "<b>⚠️ Ushbu raqam bilan ro'yxatdan o'tilmagan</b>\n"
                "<i>Iltimos, boshqa raqam bilan urinib ko'ring</i>"
            )
            await message.answer(message_text, parse_mode="HTML")
            await state.clear()
        elif result:
            await login.disconnect()
            try:
                from database.database import get_database
                db = get_database()
                
                data = await state.get_data()
                phone = data['phone']
                session_name = data['session_name']
                session_path = f"{session_name}.session"
                
                pyrogram_session = db.add_pyrogram_session(
                    phone_number=phone,
                    session_path=session_path,
                    phone_code_hash=data.get('phone_code_hash'),
                    notes=f"Avtomatik qo'shilgan: {session_name}"
                )
                
                message_text = (
                    f"<b>✅ Akkaunt Muvaffaqiyatli Qo'shildi!</b>\n\n"
                    f"<b>📱 Telefon:</b> <code>{phone}</code>\n"
                    f"<b>🏷️ Session:</b> <code>{session_name}</code>\n"
                    f"<b>🆔 ID:</b> <code>{pyrogram_session.id}</code>\n\n"
                )
                await message.answer(message_text, parse_mode="HTML")
            
            
            except Exception as e:
                await message.answer(f"✅ Akkaunt qo'shildi, lekin ma'lumotlar bazasiga saqlashda xatolik: {str(e)}")
            
            await state.clear()
        else:
            message_text = (
                "<b>❌ Noto'g'ri kod kiritildi!</b>\n\n"
                "<b>⚠️ Iltimos, qaytadan urinib ko'ring</b>\n"
                "<i>Yangi kod olish uchun /start buyrug'ini bosing</i>"
            )
            await message.answer(message_text, parse_mode="HTML")
            
    except Exception as e:
        await message.answer(f" Xatolik: {str(e)}")
        await state.clear()

@router.message(F.from_user.id == ADMIN_ID, AdminState.waiting_for_2fa_password)
async def handle_2fa_password_input(message: Message, state: FSMContext):
    password = message.text.strip()
    
    data = await state.get_data()
    login = data['login_instance']
    
    try:
        user = await login.check_2fa(password)
        
        if user and isinstance(user, PyrogramUser):
            try:
                from database.database import get_database
                db = get_database()
                
                phone = data['phone']
                session_name = data['session_name']
                
                session_path = f"{session_name}.session"
                
                pyrogram_session = db.add_pyrogram_session(
                    phone_number=phone,
                    session_path=session_path,
                    phone_code_hash=data.get('phone_code_hash'),
                    notes=f"Avtomatik qo'shilgan (2FA): {session_name}"
                )
                
                if pyrogram_session:
                    message_text = (
                        f"<b>✅ 2FA Tasdiqlandi!</b>\n"
                        f"<b>✅ Akkaunt Muvaffaqiyatli Qo'shildi!</b>\n\n"
                        f"<b>👤 Foydalanuvchi:</b> {user.first_name or ''} {user.last_name or ''}\n"
                        f"<b>📱 Telefon:</b> <code>{phone}</code>\n"
                        f"<b>🏷️ Session:</b> <code>{session_name}</code>\n"
                    )
                    await message.answer(message_text, parse_mode="HTML")
                else:
                    raise Exception("Akkaunt qo'shishda xatolik yuz berdi")
                await login.disconnect()
            except Exception as e:
                error_msg = (
                    "<b>❌ Xatolik yuz berdi!</b>\n\n"
                    f"<b>ℹ️ Xatolik tafsilotlari:</b> <code>{str(e)}</code>\n\n"
                    "<i>⚠️ Iltimos, qaytadan urinib ko'ring yoki dasturchi bilan bog'laning</i>"
                )
                await message.answer(error_msg, parse_mode="HTML")
            
            await state.clear()
        else:
            message_text = (
                "<b>❌ Xatolik yuz berdi!</b>\n\n"
                "<b>🔑 2FA parol noto'g'ri yoki tasdiqlash muvaffaqiyatsiz tugadi</b>\n\n"
                "<i>Iltimos, parolni tekshirib, qaytadan urinib ko'ring</i>"
            )
            await message.answer(message_text, parse_mode="HTML")
            
    except Exception as e:
        await message.answer(f" Xatolik: {str(e)}")
        await state.clear()

@router.callback_query(F.data.startswith("delete_session_"))
async def handle_delete_session_confirm(callback: CallbackQuery, state: FSMContext):
    if callback.from_user.id != ADMIN_ID:
        return
        
    try:
        session_id = int(callback.data.split("_")[-1])
        db = get_database()
        session = db.get_pyrogram_session(session_id)
        
        if not session:
            await callback.answer("❌ Akkaunt topilmadi!")
            return
            
        builder = InlineKeyboardBuilder()
        builder.add(InlineKeyboardButton(
            text="✅ Ha, o'chirish",
            callback_data=f"confirm_delete_{session_id}"
        ))
        builder.add(InlineKeyboardButton(
            text="❌ Bekor qilish",
            callback_data="cancel_delete"
        ))
        
        await callback.message.edit_text(
            f"<b>❗️ Rostan ham ushbu akkauntni o'chirmoqchimisiz?</b>\n\n"
            f"<b>📱 Telefon:</b> <code>{session.phone_number}</code>\n"
            f"<b>📅 Yaratilgan:</b> {session.created_at.strftime('%d.%m.%Y %H:%M')}\n"
            f"<b>🔌 Holati:</b> {'🟢 Faol' if session.is_active else '🔴 Deaktiv'}\n\n"
            "<i>⚠️ Bu amalni qaytarib bo'lmaydi!</i>",
            parse_mode="HTML",
            reply_markup=builder.as_markup()
        )
        
    except Exception as e:
        await callback.answer(f"Xatolik yuz berdi: {str(e)}", show_alert=True)

@router.callback_query(F.data.startswith("confirm_delete_"))
async def handle_confirm_delete(callback: CallbackQuery, state: FSMContext):
    if callback.from_user.id != ADMIN_ID:
        return
        
    try:
        session_id = int(callback.data.split("_")[-1])
        db = get_database()
        session = db.get_pyrogram_session(session_id)
        
        if not session:
            await callback.answer("❌ Akkaunt topilmadi!")
            return
            
        success = db.delete_pyrogram_session(session_id)
        
        if success:
            await callback.message.edit_text(
                f"<b>✅ Akkaunt muvaffaqiyatli o'chirildi</b>\n\n"
                f"<b>📱 Telefon:</b> <code>{session.phone_number}</code>\n"
                f"<b>🗑️ O'chirilgan vaqti:</b> {datetime.now().strftime('%d.%m.%Y %H:%M')}\n\n"
                "<i>✅ Akkaunt ro'yxatdan olib tashlandi</i>",
                parse_mode="HTML"
            )
        else:
            await callback.answer("❌ Akkauntni o'chirishda xatolik yuz berdi!", show_alert=True)
            
    except Exception as e:
        await callback.answer(f"Xatolik yuz berdi: {str(e)}", show_alert=True)

@router.callback_query(F.data == "cancel_delete")
async def handle_cancel_delete(callback: CallbackQuery, state: FSMContext):
    if callback.from_user.id != ADMIN_ID:
        return
        
    await state.clear()
    await callback.answer("❌ Bekor qilindi!")
    await callback.message.edit_text(
        "🔧 <b>Admin panel:</b>\n\nMavjud funksiyalar:\n📊 Statistika\n👥 Foydalanuvchilar\n📢 Broadcast\n⚙️ Sozlamalar",
        parse_mode="HTML",
        reply_markup=create_admin_keyboard(callback.from_user.id)
    )

@router.message(F.text.regexp(r'^\d+\s+[a-f0-9]{32}\s+\+\d+$'))
async def handle_payment_checker_credentials(message: Message, state: FSMContext):
    if message.from_user.id != ADMIN_ID:
        return
    
    try:
        # Parse credentials
        parts = message.text.split()
        if len(parts) != 3:
            raise ValueError("Invalid format")
            
        api_id = int(parts[0])
        api_hash = parts[1]
        phone_number = parts[2]
        
        # Validate phone number format
        if not re.match(r'^\+[0-9]{10,15}$', phone_number):
            await message.answer("❌ Noto'g'ri telefon raqam formati. Iltimos, xalqaro formatda kiriting (masalan: +998901234567)")
            return
            
        # Generate session name
        session_name = f"payment_checker_{int(time.time())}"
        session_path = f"sessions/{session_name}"
        
        # Create sessions directory if not exists
        os.makedirs("sessions", exist_ok=True)
        
        # Initialize Pyrogram client
        client = Client(
            name=session_path,
            api_id=api_id,
            api_hash=api_hash,
            workdir="sessions"
        )
        
        # Start the client to get the session string
        await client.start(phone_number)
        
        # Get session string
        session_string = await client.export_session_string()
        
        # Save session info to database
        db = get_database()
        db.add_pyrogram_session(
            phone_number=phone_number,
            session_string=session_string,
            is_payment_checker=True
        )
        
        # Stop the client
        await client.stop()
        
        await message.answer(
            f"✅ To'lov tekshiruvchi muvaffaqiyatli qo'shildi!\n\n"
            f"📱 Telefon: <code>{phone_number}</code>\n"
            f"🆔 API ID: <code>{api_id}</code>\n"
            f"🔑 API Hash: <code>{api_hash}</code>\n\n"
            f"<i>Ushbu hisob to'lovlarni avtomatik tekshirish uchun ishlatiladi.</i>",
            parse_mode="HTML"
        )
        
    except ValueError as e:
        await message.answer(
            "❌ Noto'g'ri format! Iltimos, quyidagi formatda yuboring:\n\n"
            "<code>API_ID API_HASH PHONE_NUMBER</code>\n\n"
            "<i>Masalan:</i>\n"
            "<code>1234567 abcdef1234567890abcdef12345678 +998901234567</code>",
            parse_mode="HTML"
        )
    except Exception as e:
        error_message = str(e)
        if "PHONE_NUMBER_INVALID" in error_message:
            error_msg = "❌ Noto'g'ri telefon raqam yoki API ma'lumotlari!"
        elif "PHONE_CODE_EXPIRED" in error_message:
            error_msg = "❌ Kodning amal qilish muddati tugagan. Iltimos, qaytadan urinib ko'ring."
        else:
            error_msg = f"❌ Xatolik yuz berdi: {error_message}"
            
        await message.answer(error_msg)
        
        # Clean up session file if it was created
        if 'session_path' in locals() and os.path.exists(f"{session_path}.session"):
            try:
                os.remove(f"{session_path}.session")
            except:
                pass