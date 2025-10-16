from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database.database import get_database
from database.models import User
from functions.keyboards import create_balance_manager_keyboard, create_currency_keyboard, create_admin_keyboard
from locales.translations import get_text
from config import ADMIN_ID

router = Router()

class BalanceManagerState(StatesGroup):
    waiting_for_user_id = State()
    waiting_for_amount = State()

@router.callback_query(F.data == "admin_balance_manager")
async def balance_manager_start(callback: CallbackQuery, state: FSMContext):
    if callback.from_user.id != ADMIN_ID:
        return
    
    await state.set_state(BalanceManagerState.waiting_for_user_id)
    await callback.message.edit_text(
        "💰 <b>Balans boshqaruvi</b>\n\n"
        "👤 Foydalanuvchi ID raqamini kiriting:",
        parse_mode="HTML"
    )

@router.message(BalanceManagerState.waiting_for_user_id)
async def process_user_id(message: Message, state: FSMContext):
    if message.from_user.id != ADMIN_ID:
        return
    
    try:
        user_id = int(message.text.strip())
        await state.update_data(target_user_id=user_id)
        
        db = get_database()
        user = db.get_user(user_id)
        
        if not user:
            await message.answer(
                "❌ <b>Foydalanuvchi topilmadi!</b>\n\n"
                "🔄 Iltimos, mavjud foydalanuvchi ID raqamini kiriting:",
                parse_mode="HTML"
            )
            return
        
        balance_text = (
            f"👤 <b>Foydalanuvchi ma'lumotlari:</b>\n\n"
            f"🆔 ID raqami: <code>{user.user_id}</code>\n"
            f"👤 Ism: {user.first_name}"
            f"{' ' + user.last_name if user.last_name else ''}\n"
            f"🏷️ Username: @{user.username if user.username else 'Yo‘q'}\n\n"
            f"💰 <b>Balans ma'lumotlari:</b>\n"
            f"💵 USD: <b>{user.balance_usd:.2f}</b>\n"
            f"🇺🇿 UZS: <b>{user.balance_uzs:,.0f}</b>\n"
            f"🇷🇺 RUB: <b>{user.balance_rub:.2f}</b>"
        )
        
        await message.answer(
            balance_text,
            parse_mode="HTML",
            reply_markup=create_balance_manager_keyboard()
        )
        #await state.clear()
            
    except ValueError:
        await message.answer(
            "❌ <b>Noto'g'ri format!</b>\n\n"
            "🔢 Iltimos, faqat raqam kiriting:",
            parse_mode="HTML"
        )

@router.callback_query(F.data.startswith("balance_"))
async def balance_action(callback: CallbackQuery, state: FSMContext):
    if callback.from_user.id != ADMIN_ID:
        return
    
    action = callback.data.split("_")[1]
    data = await state.get_data()
    user_id = data.get("target_user_id")
    
    if not user_id:
        await callback.answer("❌ Foydalanuvchi tanlangan emas!")
        return
    
    await state.update_data(action=action)
    
    if action in ["add", "subtract"]:
        action_text = "qo'shish" if action == "add" else "ayirish"
        await callback.message.edit_text(
            f"💰 <b>Balans {action_text}</b>\n\n"
            f"💱 Valyutani tanlang:",
            parse_mode="HTML",
            reply_markup=create_currency_keyboard(action)
        )

@router.callback_query(F.data.startswith("currency_"))
async def currency_selected(callback: CallbackQuery, state: FSMContext):
    if callback.from_user.id != ADMIN_ID:
        return
    
    parts = callback.data.split("_")
    currency = parts[1]
    action = parts[2]
    
    await state.update_data(currency=currency)
    
    currency_names = {
        "usd": "💵 USD",
        "uzs": "🇺🇿 UZS", 
        "rub": "🇷🇺 RUB"
    }
    
    action_text = "qo'shish" if action == "add" else "ayirish"
    
    await state.set_state(BalanceManagerState.waiting_for_amount)
    await callback.message.edit_text(
        f"💰 <b>Balans {action_text}</b>\n\n"
        f"💱 Valyuta: {currency_names[currency]}\n"
        f"💯 Miqdorni kiriting:",
        parse_mode="HTML"
    )

@router.message(BalanceManagerState.waiting_for_amount)
async def process_amount(message: Message, state: FSMContext):
    if message.from_user.id != ADMIN_ID:
        return
    
    try:
        amount = float(message.text.strip())
        data = await state.get_data()
        user_id = data.get("target_user_id")
        currency = data.get("currency")
        action = data.get("action")
        
        db = get_database()
        user = db.get_user(user_id)
        
        if not user:
            await message.answer("❌ Foydalanuvchi topilmadi!")
            await state.clear()
            return
        
        if action == "subtract":
            amount = -amount
        
        # Balansni yangilash
        if currency == "usd":
            new_balance = user.balance_usd + amount
            db.update_user_balance(user_id, "USD", new_balance)
        elif currency == "uzs":
            new_balance = user.balance_uzs + amount
            db.update_user_balance(user_id, "UZS", new_balance)
        elif currency == "rub":
            new_balance = user.balance_rub + amount
            db.update_user_balance(user_id, "RUB", new_balance)
        
        # Yangilangan ma'lumotlarni olish
        updated_user = db.get_user(user_id)
        
        currency_names = {
            "usd": "💵 USD",
            "uzs": "🇺🇿 UZS",
            "rub": "🇷🇺 RUB"
        }
        
        action_text = "qo'shildi" if action == "add" else "ayirildi"
        
        success_text = (
            f"✅ <b>Balans muvaffaqiyatli yangilandi!</b>\n\n"
            f"👤 Foydalanuvchi: {updated_user.first_name}\n"
            f"🆔 ID: <code>{updated_user.user_id}</code>\n"
            f"💱 Valyuta: {currency_names[currency]}\n"
            f"💰 Miqdor: <b>{abs(amount):,.2f}</b> {action_text}\n\n"
            f"📊 <b>Yangi balans:</b>\n"
            f"💵 USD: <b>{updated_user.balance_usd:.2f}</b>\n"
            f"🇺🇿 UZS: <b>{updated_user.balance_uzs:,.0f}</b>\n"
            f"🇷🇺 RUB: <b>{updated_user.balance_rub:,.0f}</b>"
        )
        
        await message.answer(
            success_text,
            parse_mode="HTML",
            reply_markup=create_admin_keyboard(message.from_user.id)
        )
        await state.clear()
            
    except ValueError:
        await message.answer(
            "❌ <b>Noto'g'ri format!</b>\n\n"
            "🔢 Iltimos, to'g'ri raqam kiriting:",
            parse_mode="HTML"
        ) 