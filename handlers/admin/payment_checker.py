from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database.models import PaymentChecker
from functions.login import Login
from functions.keyboards import create_admin_keyboard
from config import ADMIN_ID, API_ID, API_HASH
import re
import time
import os

router = Router()

class PaymentCheckerState(StatesGroup):
    waiting_for_phone = State()
    waiting_for_phone_code = State()
    waiting_for_2fa_password = State()

@router.callback_query(F.data == "add_payment_checker")
async def payment_checker_start(callback: CallbackQuery, state: FSMContext):
    if callback.from_user.id != ADMIN_ID:
        return
    
    from database.database import get_database
    db = get_database()
    existing_checker = db.get_all_payment_checkers()
    
    if existing_checker:
        existing_checker = existing_checker[0]  
        await callback.answer("❌ Mavjud to'lov tekshiruvchi bor!")
        
        from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
        keyboard = InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(
                        text="🗑️ Mavjudni o'chirish", 
                        callback_data=f"delete_payment_checker_{existing_checker.id}"
                    )
                ],
                [
                    InlineKeyboardButton(
                        text="🔙 Orqaga", 
                        callback_data="admin_panel"
                    )
                ]
            ]
        )
        
        await callback.message.edit_text(
            f"⚠️ <b>Mavjud to'lov tekshiruvchi bor!</b>\n\n"
            f"📱 <b>Telefon:</b> <code>{existing_checker.phone_number}</code>\n"
            f"🏷️ <b>Session:</b> <code>{existing_checker.session_path}</code>\n"
            f"📅 <b>Yaratilgan:</b> {existing_checker.created_at.strftime('%d.%m.%Y %H:%M')}\n\n"
            "<i>Yangi to'lov tekshiruvchi qo'shish uchun avval mavjudni o'chirishingiz kerak</i>",
            parse_mode="HTML",
            reply_markup=keyboard
        )
        return
    
    await callback.answer("To'lov tekshiruvchi qo'shish boshlandi!")
    await state.set_state(PaymentCheckerState.waiting_for_phone)
    
    await callback.message.edit_text(
        "🔹 <b>To'lov tekshiruvchi hisob qo'shish</b>\n\n"
        "📞 <b>Telefon raqamni kiriting:</b>\n"
        "<code>+998901234567</code>\n\n"
        "⚠️ <i>Xalqaro formatda bo'lishi shart</i>",
        parse_mode="HTML"
    )

@router.message(PaymentCheckerState.waiting_for_phone)
async def handle_payment_checker_phone(message: Message, state: FSMContext):
    if message.from_user.id != ADMIN_ID:
        return
    
    phone = message.text.strip()
    
    if not re.match(r'^\+[1-9]\d{1,14}$', phone):
        await message.answer(
            "❌ <b>Noto'g'ri telefon raqam format!</b>\n\n"
            "🔢 Iltimos, xalqaro formatda kiriting:\n"
            "Masalan: +998901234567",
            parse_mode="HTML"
        )
        return
    
    session_name = f"sessions/payment_checker_{int(time.time())}"
    await state.update_data(phone=phone, session_name=session_name)
    
    try:
        login = Login(API_ID, API_HASH, session_name)
        success, phone_code_hash = await login.send_code(phone)
        
        if success:
            await state.update_data(login_instance=login, phone_code_hash=phone_code_hash)
            await state.set_state(PaymentCheckerState.waiting_for_phone_code)
            
            await message.answer(
                f"✅ <b>Kod yuborildi!</b>\n\n"
                f"📱 <b>Telefon:</b> <code>{phone}</code>\n"
                f"🔢 <b>Tasdiqlash kodi yuborildi</b>\n"
                f"<i>SMS yoki Telegram xabar orqali kodingizni oling</i>\n\n"
                f"🏷️ <b>Session nomi:</b>\n"
                f"<code>{session_name}</code>",
                parse_mode="HTML"
            )
        else:
            await message.answer("❌ Kod yuborishda xatolik yuz berdi!")
            await state.clear()
            
    except Exception as e:
        await message.answer(f"❌ Xatolik: {str(e)}")
        await state.clear()

@router.message(PaymentCheckerState.waiting_for_phone_code)
async def handle_payment_checker_code(message: Message, state: FSMContext):
    if message.from_user.id != ADMIN_ID:
        return
    
    phone_code = message.text.strip()
    cleaned_code = ''.join(filter(str.isdigit, phone_code))
    
    if not cleaned_code or len(cleaned_code) != 5:
        await message.answer(
            "❌ <b>Noto'g'ri tasdiqlash kodi!</b>\n\n"
            "🔢 <b>Kod 5 ta raqamdan iborat bo'lishi kerak</b>\n"
            "<i>Iltimos, qaytadan urinib ko'ring</i>",
            parse_mode="HTML"
        )
        return
    
    data = await state.get_data()
    login = data['login_instance']
    phone = data['phone']
    phone_code_hash = data['phone_code_hash']
    
    try:
        result = await login.sign_in(phone, cleaned_code, phone_code_hash)
        
        if result == "2FA_REQUIRED":
            await state.set_state(PaymentCheckerState.waiting_for_2fa_password)
            await message.answer(
                "🔐 <b>2FA Parol Kerak</b>\n\n"
                "🔒 <b>Akkauntingizda 2FA yoqilgan</b>\n\n"
                "🔑 <b>Iltimos, 2FA parolini kiriting:</b>\n"
                "<i>Bu parol sizning hisobingizni himoya qilish uchun ishlatiladi</i>",
                parse_mode="HTML"
            )
        elif isinstance(result, bool) and result is False:
            await message.answer(
                "❌ <b>Xatolik yuz berdi!</b>\n\n"
                "⚠️ <b>Ushbu raqam bilan ro'yxatdan o'tilmagan</b>\n"
                "<i>Iltimos, boshqa raqam bilan urinib ko'ring</i>",
                parse_mode="HTML"
            )
            await state.clear()
        elif result:
            await save_payment_checker(message, state, phone, data)
        else:
            await message.answer(
                "❌ <b>Noto'g'ri kod kiritildi!</b>\n\n"
                "⚠️ <i>Iltimos, qaytadan urinib ko'ring</i>",
                parse_mode="HTML"
            )
            
    except Exception as e:
        await message.answer(f"❌ Xatolik: {str(e)}")
        await state.clear()

@router.message(PaymentCheckerState.waiting_for_2fa_password)
async def handle_payment_checker_2fa(message: Message, state: FSMContext):
    if message.from_user.id != ADMIN_ID:
        return
    
    password = message.text.strip()
    data = await state.get_data()
    login = data['login_instance']
    
    try:
        user = await login.check_2fa(password)
        
        if user:
            phone = data['phone']
            await save_payment_checker(message, state, phone, data, is_2fa=True)
        else:
            await message.answer(
                "❌ <b>Xatolik yuz berdi!</b>\n\n"
                "🔑 <b>2FA parol noto'g'ri yoki tasdiqlash muvaffaqiyatsiz</b>\n\n"
                "<i>Iltimos, parolni tekshirib, qaytadan urinib ko'ring</i>",
                parse_mode="HTML"
            )
            
    except Exception as e:
        await message.answer(f"❌ Xatolik: {str(e)}")
        await state.clear()

async def save_payment_checker(message: Message, state: FSMContext, phone: str, data: dict, is_2fa: bool = False):
    try:
        session_name = data['session_name']
        session_path = f"{session_name}.session"
        
        from database.database import get_database
        db = get_database()
        
        payment_checker = db.add_payment_checker(
            phone_number=phone,
            session_path=session_path,
            notes=f"Avtomatik qo'shilgan{' (2FA)' if is_2fa else ''}: {session_name}"
        )
        
        if payment_checker and hasattr(payment_checker, 'id'):
            success_text = (
                f"✅ <b>To'lov tekshiruvchi muvaffaqiyatli qo'shildi!</b>\n\n"
                f"📱 <b>Telefon:</b> <code>{phone}</code>\n"
                f"🏷️ <b>Session:</b> <code>{session_name}</code>\n"
                f"🆔 <b>ID:</b> <code>{payment_checker.id}</code>\n"
                f"🔐 <b>2FA:</b> {'✅ Yoqilgan' if is_2fa else '❌ Yoqilmagan'}\n\n"
                "<i>Ushbu hisob to'lovlarni avtomatik tekshirish uchun ishlatiladi</i>"
            )
            
            await message.answer(
                success_text,
                parse_mode="HTML",
                reply_markup=create_admin_keyboard(message.from_user.id)
            )
        else:
            await message.answer(
                "✅ To'lov tekshiruvchi qo'shildi, lekin ID olinmadi!"
            )
        
    except Exception as e:
        await message.answer(
            f"❌ Xatolik yuz berdi: {str(e)}"
        )
    
    await state.clear()

@router.callback_query(F.data == "view_payment_checkers")
async def view_payment_checkers(callback: CallbackQuery):
    if callback.from_user.id != ADMIN_ID:
        return
    
    await callback.answer("To'lov tekshiruvchilar ro'yxati ochildi!")
    
    try:
        from database.database import get_database
        db = get_database()
        checkers = db.get_all_payment_checkers()
        
        if not checkers:
            text = (
                "👥 <b>To'lov tekshiruvchilar</b>\n\n"
                "❌ <i>Hali hech qanday to'lov tekshiruvchi qo'shilmagan</i>"
            )
            keyboard = create_admin_keyboard(callback.from_user.id)
        else:
            text = "👥 <b>To'lov tekshiruvchilar:</b>\n\n"
            
            for checker in checkers:
                status = "🟢" if checker.is_active else "🔴"
                text += f"""<b>📱 Session:</b> <code>{checker.session_path}</code>\n"""
                text += f"""<b>📞 Telefon:</b> <code>{checker.phone_number}</code>\n"""
                text += f"""{status} | <b>⏳</b> {checker.created_at.strftime('%d.%m.%Y %H:%M')}\n"""
                text += f"""<b>🆔 ID:</b> <code>{checker.id}</code>\n"""
                text += f"""<b>⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯</b>\n\n"""
            
            text += f"\n<b>💡 Jami:</b> <b>{len(checkers)}</b> ta to'lov tekshiruvchi"
            
            from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
            keyboard = InlineKeyboardMarkup(
                inline_keyboard=[
                    [
                        InlineKeyboardButton(
                            text="🗑️ O'chirish", 
                            callback_data=f"delete_payment_checker_{checkers[0].id}"
                        )
                    ],
                    [
                        InlineKeyboardButton(
                            text="🔙 Orqaga", 
                            callback_data="admin_panel"
                        )
                    ]
                ]
            )
        
        await callback.message.edit_text(
            text,
            parse_mode="HTML",
            reply_markup=keyboard
        )
        
    except Exception as e:
        await callback.message.edit_text(
            f"❌ Xatolik: {str(e)}",
            parse_mode="HTML",
            reply_markup=create_admin_keyboard(callback.from_user.id)
        )

@router.callback_query(F.data.startswith("delete_payment_checker_"))
async def handle_delete_payment_checker(callback: CallbackQuery):
    if callback.from_user.id != ADMIN_ID:
        return
    
    try:
        checker_id = int(callback.data.split("_")[-1])
        
        from database.database import get_database
        db = get_database()
        checker = db.get_payment_checker(checker_id)
        
        if not checker:
            await callback.answer("❌ To'lov tekshiruvchi topilmadi!")
            return
        
        from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
        confirm_keyboard = InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(
                        text="✅ Ha, o'chirish", 
                        callback_data=f"confirm_checker_delete_{checker_id}"
                    ),
                    InlineKeyboardButton(
                        text="❌ Bekor qilish", 
                        callback_data="view_payment_checkers"
                    )
                ]
            ]
        )
        
        await callback.message.edit_text(
            f"❗️ <b>Rostan ham ushbu to'lov tekshiruvchini o'chirmoqchimisiz?</b>\n\n"
            f"📱 <b>Telefon:</b> <code>{checker.phone_number}</code>\n"
            f"🏷️ <b>Session:</b> <code>{checker.session_path}</code>\n"
            f"📅 <b>Yaratilgan:</b> {checker.created_at.strftime('%d.%m.%Y %H:%M')}\n"
            f"🔌 <b>Holati:</b> {'🟢 Faol' if checker.is_active else '🔴 Deaktiv'}\n\n"
            "<i>⚠️ Bu amalni qaytarib bo'lmaydi!</i>",
            parse_mode="HTML",
            reply_markup=confirm_keyboard
        )
        
    except Exception as e:
        await callback.answer(f"Xatolik yuz berdi: {str(e)}", show_alert=True)

@router.callback_query(F.data.startswith("confirm_checker_delete_"))
async def handle_confirm_delete_checker(callback: CallbackQuery):
    if callback.from_user.id != ADMIN_ID:
        return
    
    try:
        checker_id = int(callback.data.split("_")[-1])
        
        from database.database import get_database
        db = get_database()
        checker = db.get_payment_checker(checker_id)
        
        if not checker:
            await callback.answer("❌ To'lov tekshiruvchi topilmadi!")
            return
        
        session_file_path = f"{checker.session_path}.session"
        if os.path.exists(session_file_path):
            try:
                os.remove(session_file_path)
            except Exception as e:
                print(f"Session faylini o'chirishda xatolik: {e}")
        
        success = db.delete_payment_checker(checker_id)
        
        if success:
            await callback.message.edit_text(
                f"✅ <b>To'lov tekshiruvchi muvaffaqiyatli o'chirildi!</b>\n\n"
                f"📱 <b>Telefon:</b> <code>{checker.phone_number}</code>\n"
                f"🏷️ <b>Session:</b> <code>{checker.session_path}</code>\n"
                f"🗑️ <b>O'chirilgan vaqti:</b> {time.strftime('%d.%m.%Y %H:%M')}\n\n"
                "<i>✅ To'lov tekshiruvchi ro'yxatdan olib tashlandi</i>",
                parse_mode="HTML",
                reply_markup=create_admin_keyboard(callback.from_user.id)
            )
        else:
            await callback.answer("❌ To'lov tekshiruvchini o'chirishda xatolik yuz berdi!", show_alert=True)
            
    except Exception as e:
        await callback.answer(f"Xatolik yuz berdi: {str(e)}", show_alert=True) 