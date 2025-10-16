from aiogram import Router, F
from aiogram.types import CallbackQuery
from aiogram.fsm.context import FSMContext
from locales.translations import get_text
from functions.keyboards import create_main_keyboard, create_channels_keyboard
from database.database import get_database

router = Router()

@router.callback_query(F.data == "channels")
async def callback_channels(callback: CallbackQuery):
    user_id = callback.from_user.id
    await callback.answer("Kanallar sahifasi ochildi!")
    
    db = get_database()
    channels = db.get_user_channels(user_id)
    
    if not channels:
        channels_text = get_text("channels_empty", user_id)
    else:
        channels_list = []
        for idx, channel in enumerate(channels, start=1):
            if channel.channel_username:
                channel_link = f"https://t.me/{channel.channel_username}"
                channel_text = f"<b>{idx}.</b> <a href='{channel_link}'>{escape_html(channel.channel_name)}</a>"
            else:
                try:
                    chat_member = await callback.bot.get_chat_member(channel.channel_id, callback.bot.id)
                    if chat_member.status in ['administrator', 'creator']:
                        invite_link = await callback.bot.create_chat_invite_link(
                            chat_id=channel.channel_id,
                            creates_join_request=True
                        )
                        channel_link = invite_link.invite_link
                        channel_text = f"<b>{idx}.</b> <a href='{channel_link}'>{escape_html(channel.channel_name)}</a> 🔗"
                    else:
                        channel_link = f"https://t.me/c/{str(channel.channel_id)[4:]}"
                        channel_text = f"<b>{idx}.</b> <a href='{channel_link}'>{escape_html(channel.channel_name)}</a>"
                except Exception as e:
                    print(f"Error creating invite link for channel {channel.channel_id}: {e}")
                    channel_link = f"https://t.me/c/{str(channel.channel_id)[4:]}"
                    channel_text = f"<b>{idx}.</b> <a href='{channel_link}'>{escape_html(channel.channel_name)}</a>"
            
            channels_list.append(channel_text)
        
        channels_text = get_text("channels_list", user_id, channels_list="\n".join(channels_list))

    await callback.message.edit_text(
        channels_text, 
        parse_mode="HTML",
        reply_markup=create_channels_keyboard(channels, user_id),
        disable_web_page_preview=True
    )


@router.callback_query(F.data == "back")
async def callback_back(callback: CallbackQuery, state: FSMContext):
    user_id = callback.from_user.id
    await callback.answer("Orqaga qaytildi!")
    await state.clear()
    
    welcome_text = get_text("start", user_id)
    await callback.message.edit_text(
        welcome_text,
        parse_mode="HTML",
        reply_markup=create_main_keyboard(user_id)
    ) 

def escape_html(text: str) -> str:
    if not text:
        return ""
    
    text = text.replace("&", "&amp;")
    text = text.replace("<", "&lt;")
    text = text.replace(">", "&gt;")
    text = text.replace('"', "&quot;")
    text = text.replace("'", "&#39;")
    
    return text 