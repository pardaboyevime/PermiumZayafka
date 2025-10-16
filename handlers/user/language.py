from aiogram import Router, F
from aiogram.types import CallbackQuery
from aiogram.fsm.context import FSMContext
from locales.translations import get_text, set_language
from functions.keyboards import create_main_keyboard, create_language_keyboard

router = Router()

@router.callback_query(F.data == "language")
async def callback_language(callback: CallbackQuery):
    user_id = callback.from_user.id
    await callback.answer("Til tanlash sahifasi ochildi!")
    
    language_text = get_text("language_selection", user_id)
    await callback.message.edit_text(
        language_text,
        parse_mode="HTML",
        reply_markup=create_language_keyboard()
    )

@router.callback_query(F.data.startswith("lang_"))
async def callback_language_selection(callback: CallbackQuery):
    user_id = callback.from_user.id
    language = callback.data.split("_")[1]
    
    set_language(user_id, language)
    await callback.answer(get_text("language_changed", user_id))
    
    welcome_text = get_text("start", user_id)
    await callback.message.edit_text(
        welcome_text,
        parse_mode="HTML",
        reply_markup=create_main_keyboard(user_id)
    ) 