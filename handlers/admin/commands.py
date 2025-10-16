from aiogram import Router, F
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from functions.keyboards import create_admin_keyboard
from locales.translations import get_text
from config import ADMIN_ID

router = Router()

@router.message(F.text == "/admin")
async def cmd_admin(message: Message):
    if message.from_user.id != ADMIN_ID:
        return
    
    user_id = message.from_user.id
    admin_text = get_text("admin_panel", user_id)
    
    await message.answer(
        admin_text,
        parse_mode="HTML",
        reply_markup=create_admin_keyboard(user_id)
    )

@router.message(F.text == "/stats")
async def cmd_stats(message: Message):
    stats_text = """
📊 **Bot statistikasi:**
👥 Jami foydalanuvchilar: 0
📅 Bugun faol: 0
📈 Haftalik o'sish: 0%
📉 Oylik o'sish: 0%
    """
    await message.answer(stats_text, parse_mode="Markdown")

@router.message(F.text == "/broadcast")
async def cmd_broadcast(message: Message, state: FSMContext):
    await state.set_state("waiting_for_broadcast_message")
    await message.answer(
        "📢 Xabar yuborish rejimi\n\n"
        "Yubormoqchi bo'lgan xabaringizni yozing:"
    )

@router.message(F.text == "/users")
async def cmd_users(message: Message):
    users_text = """
👥 **Foydalanuvchilar ro'yxati:**
📊 Jami: 0 ta foydalanuvchi
📅 Oxirgi 24 soat: 0 ta yangi
📈 Faol foydalanuvchilar: 0 ta
    """
    await message.answer(users_text, parse_mode="Markdown")

@router.message(F.text == "/settings")
async def cmd_settings(message: Message):
    settings_text = """
⚙️ **Bot sozlamalari:**
🔧 Bot holati: Faol
📊 Database: SQLite
🔄 Yangilanish: Avtomatik
📝 Logging: Faol
    """
    await message.answer(settings_text, parse_mode="Markdown") 