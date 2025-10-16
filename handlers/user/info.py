from aiogram import Router, F
from aiogram.types import CallbackQuery
from aiogram.fsm.context import FSMContext
from locales.translations import get_text
from functions.keyboards import create_main_keyboard, create_back_to_main_keyboard
from config import DEVELOPER_USERNAME
from database.database import get_database

router = Router()

@router.callback_query(F.data == "manual")
async def callback_manual(callback: CallbackQuery):
	user_id = callback.from_user.id
	await callback.answer("Qo'llanma ochildi!")
	manual_text = get_text("manual", user_id)
	await callback.message.edit_text(
		manual_text,
		parse_mode="HTML",
		reply_markup=create_back_to_main_keyboard(user_id)
	)

@router.callback_query(F.data == "developer")
async def callback_developer(callback: CallbackQuery):
	user_id = callback.from_user.id
	await callback.answer("Dasturchi ma'lumotlari!")
	developer_text = get_text("developer", user_id, developer_username=DEVELOPER_USERNAME)
	await callback.message.edit_text(
		developer_text,
		parse_mode="HTML",
		reply_markup=create_back_to_main_keyboard(user_id)
	)


@router.callback_query(F.data == "support")
async def callback_support(callback: CallbackQuery):
	user_id = callback.from_user.id
	await callback.answer("Support")
	support_username = DEVELOPER_USERNAME
	text = get_text("support_info", user_id, support_username=support_username)
	await callback.message.edit_text(
		text,
		parse_mode="HTML",
		reply_markup=create_back_to_main_keyboard(user_id)
	) 