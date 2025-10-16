from aiogram import Router, F
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from functions.keyboards import create_main_keyboard
from locales.translations import get_text
from config import DEVELOPER_USERNAME

router = Router()

@router.message(F.text == "/start")
async def cmd_start(message: Message):
    user_id = message.from_user.id
    
    from database.database import get_database
    db = get_database()

    existing_user = db.get_user(user_id)
    if not existing_user:
        db.add_user(
            user_id=user_id,
            username=message.from_user.username,
            first_name=message.from_user.first_name,
            last_name=message.from_user.last_name,
            language_code=message.from_user.language_code
        )
        print(f"New user added: {user_id} with language: {message.from_user.language_code}")
    welcome_text = get_text("start", user_id)
    
    await message.answer(
        welcome_text,
        parse_mode="HTML",
        reply_markup=create_main_keyboard(user_id)
    )

@router.message(F.text == "/language")
async def cmd_language(message: Message):
    user_id = message.from_user.id
    language_text = get_text("language_selection", user_id)
    
    from functions.keyboards import create_language_keyboard
    
    await message.answer(
        language_text,
        parse_mode="HTML",
        reply_markup=create_language_keyboard()
    ) 