from aiogram import Router, F
from aiogram.types import ChatJoinRequest
from aiogram import Bot
from locales.translations import get_text
from database.database import get_database
from functions.payment_utils import deduct_cost_for_requests_with_details, has_sufficient_balance
router = Router()

@router.chat_join_request()
async def handle_chat_join_request(event: ChatJoinRequest, bot: Bot):
	user_id = event.from_user.id
	chat_id = event.chat.id
	db = get_database()
	channel = db.get_channel_info_by_channel_id(chat_id)
	if not channel:
		return
	creator_id = channel.user_id
	if getattr(channel, 'log_join_requests', False):
		db.add_join_request(user_id=user_id, channel_id=channel.id, request_text=None)
		await bot.send_message(user_id, get_text("ad_message", user_id), parse_mode="HTML")
	if getattr(channel, 'auto_approve_requests', False):
		text = get_text("ad_message", user_id)
		succes = has_sufficient_balance(creator_id, 1)
		if succes:
			try:
				await bot.send_message(user_id, text, parse_mode="HTML")
			except Exception:
				pass
			try:
				await bot.approve_chat_join_request(chat_id=chat_id, user_id=user_id)
				try:
					deduct_cost_for_requests_with_details(creator_id, 1)
				except Exception as e:
					print(f"Error sending message: {e}")
			except Exception:
				pass 