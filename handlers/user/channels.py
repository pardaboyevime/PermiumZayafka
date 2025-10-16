import html
import re
import random
import os
import asyncio
import logging
from typing import Optional
from datetime import datetime, timedelta

from aiogram import Router, F
from aiogram.types import CallbackQuery, Message, ReplyKeyboardRemove
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from pyrogram import Client
from pyrogram.errors import UserAlreadyParticipant
from sqlalchemy.orm import Session

from config import API_ID, API_HASH
from database.database import get_database, Database
from database.models import Application, PyrogramSession, Channel
from locales.translations import get_text as _get_text, get_language
from functions.keyboards import (
    create_main_keyboard, 
    create_channels_keyboard, 
    create_add_channel_keyboard, 
    create_check_events_keyboard, 
    create_interval_selection_keyboard,
    create_action_type_keyboard
)
from functions.userbot import get_join_requests_with_filters, get_join_requests_statistics
from functions.payment_utils import has_sufficient_balance, deduct_cost_for_requests, calculate_cost, get_user_balance, deduct_cost_for_requests_with_details

logger = logging.getLogger(__name__)

def create_inline_keyboard(buttons):
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    keyboard = []
    for text, callback_data in buttons:
        keyboard.append([InlineKeyboardButton(text=text, callback_data=callback_data)])
    return InlineKeyboardMarkup(inline_keyboard=keyboard)

class QuantityStates(StatesGroup):
    waiting_for_quantity = State()
    
    class Config:
        arbitrary_types_allowed = True

router = Router()
db = get_database()

@router.callback_query(F.data == "add_channel")
async def callback_add_channel(callback: CallbackQuery):
    user_id = callback.from_user.id
    await callback.answer(_get_text("add_channel_page_opened", user_id))
    
    add_channel_text = _get_text("add_channel_info", user_id)
    
    await callback.message.answer(
        add_channel_text,
        parse_mode="HTML",
        reply_markup=create_add_channel_keyboard(user_id)
    )

@router.message(F.chat_shared)
async def handle_chat_shared(message: Message):
    user_id = message.from_user.id
    
    temp_message = await message.answer(
        _get_text("processing_channel", user_id),
        parse_mode="HTML",
        reply_markup=ReplyKeyboardRemove()
    )
    
    if message.chat_shared.request_id == 1:
        chat_id = message.chat_shared.chat_id
        
        db = get_database()
        
        try:
            chat_info = await message.bot.get_chat(chat_id)
            
            channel = db.add_channel(
                user_id=user_id,
                channel_name=chat_info.title,
                channel_username=chat_info.username,
                channel_id=chat_id,
                chat_type='channel'
            )
            
            try:
                members_count = await message.bot.get_chat_member_count(chat_id)
                members_count_str = f"{members_count:,}"
            except:
                members_count_str = "N/A"
            
            try:
                await temp_message.delete()
            except:
                pass
            
            success_text = _get_text("channel_added_success", user_id, 
                                   channel_title=chat_info.title,
                                   channel_id=chat_id,
                                   members_count=members_count_str)
            
            success_msg = await message.answer(
                success_text,
                parse_mode="HTML",
                reply_markup=create_main_keyboard(user_id)
            )
            
            
            
        except Exception as e:
            try:
                await temp_message.delete()
            except:
                pass
                
            error_text = _get_text("channel_add_error", user_id, error=str(e))
            error_msg = await message.answer(
                error_text,
                parse_mode="HTML",
                reply_markup=create_main_keyboard(user_id)
            )
            
            await asyncio.sleep(3)
            try:
                await error_msg.edit_reply_markup(reply_markup=None)
            except:
                pass
    
    elif message.chat_shared.request_id == 2:
        chat_id = message.chat_shared.chat_id
        
        db = get_database()
        
        try:
            chat_info = await message.bot.get_chat(chat_id)
            
            channel = db.add_channel(
                user_id=user_id,
                channel_name=chat_info.title,
                channel_username=chat_info.username,
                channel_id=chat_id,
                chat_type='group'
            )
            
            try:
                members_count = await message.bot.get_chat_member_count(chat_id)
                members_count_str = f"{members_count:,}"
            except:
                members_count_str = "N/A"
            
            try:
                await temp_message.delete()
            except:
                pass
            
            success_text = _get_text("group_added_success", user_id, 
                                   group_title=chat_info.title,
                                   group_id=chat_id,
                                   members_count=members_count_str)
            
            success_msg = await message.answer(
                success_text,
                parse_mode="HTML",
                reply_markup=create_main_keyboard(user_id)
            )
            
        except Exception as e:
            print(f"Guruh qo'shishda xatolik: {e}")
            
            try:
                await temp_message.delete()
            except:
                pass
                
            error_text = _get_text("group_add_error", user_id, error=str(e))
            error_msg = await message.answer(
                error_text,
                parse_mode="HTML",
                reply_markup=create_main_keyboard(user_id)
            )
            
            await asyncio.sleep(3)
            try:
                await error_msg.edit_reply_markup(reply_markup=None)
            except:
                pass

@router.message(F.text == "❌ Bekor qilish" or F.text == "❌ Cancel" or F.text =="❌ Отмена")
async def handle_cancel_add_channel(message: Message):
    user_id = message.from_user.id
    
    cancel_text = _get_text("cancel_add_channel", user_id)
    temp_message = await message.answer(
        "❌",
        parse_mode="HTML",
        reply_markup=ReplyKeyboardRemove()
    )
    await message.bot.delete_message(message.chat.id, temp_message.message_id)
    await message.answer(
        cancel_text,
        parse_mode="HTML",
        reply_markup=create_main_keyboard(user_id)
    ) 

@router.callback_query(F.data.startswith("channel_"))
async def callback_channel(callback: CallbackQuery):
    if not callback.message:
        return
        
    user_id = callback.from_user.id
    
    try:
        try:
            channel_id = int(callback.data.split("_")[1])
        except (IndexError, ValueError) as e:
            logger.error(f"Invalid channel ID in callback data: {callback.data}")
            await callback.answer(_get_text("invalid_request", user_id))
            return
            
        await callback.answer(_get_text("please_wait", user_id))
        
        db = get_database()
        if not db:
            raise Exception("Database connection failed")
            
        channel_info = db.get_channel_info(channel_id)
        if not channel_info:
            await callback.message.edit_text(
                _get_text("channel_not_found", user_id),
                reply_markup=create_main_keyboard(user_id)
            )
            return
        
        try:
            channel_username = getattr(channel_info, 'channel_username', None)
            if not channel_username:
                try:
                    chat_member = await callback.bot.get_chat_member(channel_info.channel_id, callback.bot.id)
                    if chat_member.status in ['administrator', 'creator']:
                        invite_link = await callback.bot.create_chat_invite_link(
                            chat_id=channel_info.channel_id,
                            creates_join_request=True
                        )
                        channel_username = f"Link: 🔗 {invite_link.invite_link}"
                    else:
                        channel_username = f"Link: https://t.me/c/{str(channel_info.channel_id)[4:]}"
                except Exception as e:
                    print(f"Error creating invite link: {e}")
                    channel_username = f"Link: https://t.me/c/{str(channel_info.channel_id)[4:]}"
            else:
                channel_username = f"Username: @{channel_username}"
            
            channel_text = _get_text(
                "channel_info_page", 
                user_id,
                channel_name=html.escape(str(getattr(channel_info, 'channel_name', 'Unknown'))),
                channel_id=getattr(channel_info, 'channel_id', 'N/A'),
                channel_username=html.escape(str(channel_username))
            )
        except Exception as e:
            print(f"Error formatting channel text: {e}")
            raise Exception(_get_text("error_formatting_info", user_id))
        
        auto_approve = getattr(channel_info, 'auto_approve_requests', False)
        log_requests = getattr(channel_info, 'log_join_requests', False)
        
        try:
            keyboard = create_check_events_keyboard(
                user_id=user_id,
                channel_id=getattr(channel_info, 'channel_id'),
                auto_approve=auto_approve,
                log_requests=log_requests
            )
        except Exception as e:
            print(f"Error creating keyboard: {e}")
            raise Exception(_get_text("error_creating_keyboard", user_id))
        
        await callback.message.edit_text(
            channel_text,
            parse_mode="HTML",
            reply_markup=keyboard
        )
        
    except Exception as e:
        print(f"Error in callback_channel for user {user_id}")
        
        try:
            error_text = _get_text("channel_error", user_id, error=str(e))
            await callback.message.edit_text(
                error_text,
                reply_markup=create_main_keyboard(user_id),
                parse_mode="HTML"
            )
        except Exception as inner_e:
            print(f"Failed to send error message: {inner_e}")
            try:
                await callback.answer(_get_text("error_occurred", user_id), show_alert=True)
            except:
                pass

async def show_action_type_selection(callback: CallbackQuery, channel_id: int, is_confirmation: bool):
    user_id = callback.from_user.id
    action = _get_text("confirm_action" if is_confirmation else "cancel_action", user_id)
    
    await callback.message.edit_text(
        _get_text("select_action_type", user_id, action=action),
        parse_mode="HTML",
        reply_markup=create_action_type_keyboard(user_id, channel_id, is_confirmation)
    )

async def show_interval_selection(callback: CallbackQuery, channel_id: int, is_confirmation: bool):
    user_id = callback.from_user.id
    action = _get_text("confirm_action" if is_confirmation else "cancel_action", user_id)
    
    await callback.message.edit_text(
        _get_text("select_interval", user_id, action=action),
        parse_mode="HTML",
        reply_markup=create_interval_selection_keyboard(user_id, channel_id, is_confirmation)
    )

async def prompt_quantity_input(callback: CallbackQuery, channel_id: int, is_confirmation: bool, state: FSMContext, interval_days: Optional[int] = None, is_nakrutka: bool = False):
    user_id = callback.from_user.id
    action = _get_text("confirm_action" if is_confirmation else "cancel_action", user_id)
    
    await state.update_data(
        channel_id=channel_id,
        is_confirmation=is_confirmation,
        interval_days=interval_days,
        is_nakrutka=is_nakrutka
    )
    
    prompt_text = _get_text("enter_quantity", user_id).format(action=action)
    
    if interval_days:
        prompt_text += f"\n\n{_get_text('interval_days', user_id).format(days=interval_days)}"
    
    if is_nakrutka:
        prompt_text += f"\n{_get_text('nakrutka_mode_enabled', user_id)}"
    
    await callback.message.answer(
        prompt_text,
        parse_mode="HTML"
    )
    await state.set_state(QuantityStates.waiting_for_quantity)


@router.message(QuantityStates.waiting_for_quantity)
async def handle_quantity_input(message: Message, state: FSMContext):
    user_id = message.from_user.id
    db = get_database()
    await message.answer(_get_text("please_wait", user_id), parse_mode="HTML")
    try:
        data = await state.get_data()
        channel_id = data.get("channel_id")
        is_confirmation = data.get("is_confirmation", False)

        try:
            quantity = int(message.text.strip())
        except ValueError:
            await message.answer(_get_text("invalid_quantity", user_id), parse_mode="HTML")
            return

        if not has_sufficient_balance(user_id, quantity):
            cost = calculate_cost(quantity)
            balance = get_user_balance(user_id)
            insufficient_text = _get_text("insufficient_balance", user_id).format(
                required_usd=cost['usd'] if cost else 0,
                required_uzs=cost['uzs'] if cost else 0,
                required_rub=cost['rub'] if cost else 0,
                current_usd=balance['usd'] if balance else 0,
                current_uzs=balance['uzs'] if balance else 0,
                current_rub=balance['rub'] if balance else 0
            )
            await message.answer(insufficient_text, parse_mode="HTML")
            await state.clear()
            return

        session = await get_available_session_for_channel(channel_id)
        if not session:
            await message.answer(_get_text("no_active_accounts", user_id), parse_mode="HTML")
            await state.clear()
            return

        try:
            admin_ok = await make_admin_in_channel(session, channel_id, message.bot)
        except Exception as e:
            print(f"[ERROR] Admin qilishda xatolik: {e}")
            await message.answer(_get_text("admin_add_error", user_id), parse_mode="HTML")
            await state.clear()
            return

        if not admin_ok:
            await message.answer(_get_text("admin_add_error", user_id), parse_mode="HTML")
            await state.clear()
            return

        sessions = db.SessionLocal()
        pyrogram_session = sessions.query(PyrogramSession).filter(PyrogramSession.id == session).first()
        if not pyrogram_session:
            print(f"[ERROR] Session topilmadi: {session}")
            await message.answer(_get_text("session_not_found", user_id), parse_mode="HTML")
            sessions.close()
            await state.clear()
            return

        session_name = pyrogram_session.session_path.replace('.session', '')
        print(f"[INFO] Session: {session_name}")
        client = Client(session_name, API_ID, API_HASH)

        try:
            await client.start()
        except Exception as e:
            print(f"[ERROR] Clientni ishga tushirishda xatolik: {e}")
            await message.answer(_get_text("client_start_error", user_id), parse_mode="HTML")
            sessions.close()
            await state.clear()
            return
        
        try:
            processing_msg = await message.answer(
                _get_text("processing_requests_quantity", user_id, quantity=quantity),
                parse_mode="HTML"
            )
            
            from functions.userbot import process_join_requests_last_n
            action = "approve" if is_confirmation else "decline"
            result = await process_join_requests_last_n(
                client, channel_id, action=action, last_n=quantity, filter_nakrutka=False
            )
            
            try:
                await processing_msg.delete()
            except Exception as e:
                print(f"[INFO] Could not delete processing message: {e}")
        except Exception as e:
            print(f"[ERROR] So'rovlarni qayta ishlashda xatolik: {e}")
            await client.stop()
            sessions.close()
            await message.answer(_get_text("process_requests_error", user_id), parse_mode="HTML")
            await state.clear()
            return

        await client.stop()

        if result.get("status") == "success":
            d = result["result"]
            if is_confirmation:
                action_text = _get_text("confirm_action", user_id)
                stats_text = (
                    f"{_get_text('approved_count', user_id)}: {d['approved']}\n"
                    f"{_get_text('error_count', user_id)}: {d['failed']}\n"
                    f"{_get_text('skipped_count', user_id)}: {d['skipped']}"
                )
            else:
                action_text = _get_text("cancel_action", user_id)
                stats_text = (
                    f"{_get_text('declined_count', user_id)}: {d['declined']}\n"
                    f"{_get_text('error_count', user_id)}: {d['failed']}"
                )

            try:
                channel_info = db.get_channel_info(channel_id)
                channel_name = channel_info.channel_name if channel_info else f"{channel_id}"
            except Exception as e:
                print(f"[ERROR] Kanal ma'lumotlarini olishda xatolik: {e}")
                sessions.close()
                channel_name = f"{channel_id}"

            try:
                db_session = db.SessionLocal()
                application = db_session.query(Application).filter(
                    Application.channel_id == channel_id,
                    Application.user_id == user_id,
                    Application.status == 'pending'
                ).order_by(Application.created_at.desc()).first()
                
                if application:
                    application.status = 'completed' if is_confirmation else 'cancelled'
                    application.processed_at = datetime.now()
                    application.session_id = session
                    db_session.commit()
                    print(f"[INFO] Application {application.id} marked as {application.status}")
            except Exception as e:
                print(f"[ERROR] Failed to update application status: {e}")
                if 'db_session' in locals():
                    db_session.rollback()
            finally:
                if 'db_session' in locals():
                    db_session.close()

            if result.get("status") == "success" and is_confirmation:
                successful_requests = d.get('approved', 0)
                if successful_requests > 0:
                    deduct_info = deduct_cost_for_requests_with_details(user_id, successful_requests)
                    if not deduct_info.get('success'):
                        print(f"[ERROR] Failed to deduct balance for user {user_id}")
                    else:
                        print(f"[INFO] Successfully deducted {deduct_info['amount']} {deduct_info['currency']} for {successful_requests} requests")
            
            deducted_text = ""
            if is_confirmation and d.get('approved', 0) > 0:
                di = locals().get('deduct_info') if 'deduct_info' in locals() else None
                if di and di.get('success'):
                    if di['currency'] == 'USD':
                        deducted_text = f"\n💳 {_get_text('deducted_amount', user_id)}: ${di['amount']:.3f}"
                    elif di['currency'] == 'UZS':
                        deducted_text = f"\n💳 {_get_text('deducted_amount', user_id)}: {int(di['amount']):,} so'm".replace(',', ' ')
                    else:
                        deducted_text = f"\n💳 {_get_text('deducted_amount', user_id)}: ₽{di['amount']:.2f}"
            
            text = (
                f"{_get_text('requests_successfully_processed', user_id)}\n\n"
                f"📌 {_get_text('channel_label', user_id)}: <code>{channel_name}</code>\n"
                f"{_get_text('statistics', user_id)}\n"
                f"{_get_text('total_requests', user_id)}: {result['total_requests']}\n"
                f"{_get_text('filtered_requests', user_id)}: {result['filtered_requests']}\n"
                f"{_get_text('nakrutka_requests', user_id)}: {result['nakrutka_requests']}\n"
                f"{deducted_text}\n\n"
                f"{stats_text}"
            )
        else:
            error_message = result.get('message', _get_text('unknown_error', user_id))
            text = _get_text('unknown_error_with_message', user_id, message=error_message)

        await message.answer(text, parse_mode="HTML")
        await state.clear()

    except Exception as e:
        print(f"[FATAL ERROR] {e}")
        await message.answer(_get_text("internal_error", user_id), parse_mode="HTML")
        if 'sessions' in locals():
            sessions.close()
        await state.clear()

@router.callback_query(F.data.startswith("interval_"))
async def handle_interval_selection(callback: CallbackQuery):
    user_id = callback.from_user.id
    parts = callback.data.split("|")
    interval_days = int(parts[0].split("_")[1])
    channel_id = int(parts[1])
    is_confirmation = parts[2] == "1"
    await callback.message.answer(_get_text("please_wait", user_id), parse_mode="HTML")
    try:
        db = get_database()
        channel_info = db.get_channel_info(channel_id)
        channel_name = channel_info.channel_name if channel_info else f"Kanal {channel_id}"
        
        end_date = datetime.now()
        start_date = end_date - timedelta(days=interval_days) if interval_days > 0 else None
        


        session = await get_available_session_for_channel(channel_id)
        if not session:
            no_account_text = _get_text("no_active_accounts", user_id)
            await callback.message.edit_text(no_account_text, parse_mode="HTML")
            return

        try:
            admin_ok = await make_admin_in_channel(session, channel_id, callback.message.bot)
        except Exception as e:
            print(f"[ERROR] Admin qilishda xatolik: {e}")
            await callback.message.edit_text(_get_text("admin_add_error", user_id), parse_mode="HTML")
            return

        if not admin_ok:
            await callback.message.edit_text(_get_text("admin_add_error", user_id), parse_mode="HTML")
            return

        sessions = db.SessionLocal()
        pyrogram_session = sessions.query(PyrogramSession).filter(PyrogramSession.id == session).first()
        if not pyrogram_session:
            print(f"[ERROR] Session topilmadi: {session}")
            await callback.message.edit_text(_get_text("session_not_found", user_id), parse_mode="HTML")
            sessions.close()
            return

        session_name = pyrogram_session.session_path.replace('.session', '')
        print(f"[INFO] Session: {session_name}")
        client = Client(session_name, API_ID, API_HASH)

        try:
            await client.start()
            
            requests_data = await get_join_requests_with_filters(client, channel_id)
            if not requests_data or requests_data['status'] != 'success':
                no_requests_text = _get_text("no_requests_found", user_id)
                await callback.message.edit_text(no_requests_text, parse_mode="HTML")
                await client.stop()
                sessions.close()
                return

            request_count = requests_data['total']
            if not has_sufficient_balance(user_id, request_count):
                cost = calculate_cost(request_count)
                balance = get_user_balance(user_id)
                insufficient_text = _get_text("insufficient_balance", user_id).format(
                    required_usd=cost['usd'] if cost else 0,
                    required_uzs=cost['uzs'] if cost else 0,
                    required_rub=cost['rub'] if cost else 0,
                    current_usd=balance['usd'] if balance else 0,
                    current_uzs=balance['uzs'] if balance else 0,
                    current_rub=balance['rub'] if balance else 0
                )
                await callback.message.edit_text(insufficient_text, parse_mode="HTML")
                await client.stop()
                sessions.close()
                return
            
            processing_msg = await callback.message.answer(
                _get_text("processing_requests_interval" if interval_days > 0 else "processing_requests_all_time", 
                         user_id, 
                         days=interval_days if interval_days > 0 else '999999'),
                parse_mode="HTML"
            )
            
            from functions.userbot import process_join_requests_with_filters
            action = 'approve' if is_confirmation else 'decline'
            
            result = await process_join_requests_with_filters(
                app=client,
                chat_id=channel_id,
                action=action,
                days_back=interval_days if interval_days > 0 else None,
                filter_nakrutka=False
            )
            
            try:
                await processing_msg.delete()
            except Exception as e:
                print(f"[INFO] Could not delete processing message: {e}")
                
            if result['status'] == 'success':
                action_text = _get_text("confirm_action" if is_confirmation else "cancel_action", user_id)
                interval_text = _get_text("all_time", user_id) if interval_days == 0 else _get_text("last_days", user_id).format(interval_days)
                
                result_data = result['result']
                if action == 'approve':
                    stats_text = (
                        f"{_get_text('approved_count', user_id)}: {result_data['approved']}\n"
                        f"{_get_text('error_count', user_id)}: {result_data['failed']}\n"
                        f"{_get_text('skipped_count', user_id)}: {result_data['skipped']}"
                    )
                else:
                    stats_text = (
                        f"{_get_text('declined_count', user_id)}: {result_data['declined']}\n"
                        f"{_get_text('error_count', user_id)}: {result_data['failed']}"
                    )
                
                try:
                    db_session = db.SessionLocal()
                    application = db_session.query(Application).filter(
                        Application.channel_id == channel_id,
                        Application.user_id == user_id,
                        Application.status == 'pending'
                    ).order_by(Application.created_at.desc()).first()
                    
                    if application:
                        application.status = 'completed' if is_confirmation else 'cancelled'
                        application.processed_at = datetime.now()
                        application.session_id = session
                        db_session.commit()
                        print(f"[INFO] Application {application.id} marked as {application.status}")
                except Exception as e:
                    print(f"[ERROR] Failed to update application status: {e}")
                    db_session.rollback()
                finally:
                    if 'db_session' in locals():
                        db_session.close()

                if result['status'] == 'success' and is_confirmation:
                    successful_requests = result_data.get('approved', 0)
                    if successful_requests > 0:
                        deduct_info = deduct_cost_for_requests_with_details(user_id, successful_requests)
                        if not deduct_info.get('success'):
                            print(f"[ERROR] Failed to deduct balance for user {user_id}")
                        else:
                            print(f"[INFO] Successfully deducted {deduct_info['amount']} {deduct_info['currency']} for {successful_requests} requests")
                
                deducted_text = ""
                if is_confirmation and result_data.get('approved', 0) > 0:
                    di = locals().get('deduct_info') if 'deduct_info' in locals() else None
                    if di and di.get('success'):
                        if di['currency'] == 'USD':
                            deducted_text = f"\n💳 {_get_text('deducted_amount', user_id)}: ${di['amount']:.3f}"
                        elif di['currency'] == 'UZS':
                            deducted_text = f"\n💳 {_get_text('deducted_amount', user_id)}: {int(di['amount']):,} so'm".replace(',', ' ')
                        else:
                            deducted_text = f"\n💳 {_get_text('deducted_amount', user_id)}: ₽{di['amount']:.2f}"
                
                success_text = (
                    f"{_get_text('requests_successfully_processed', user_id)}\n\n"
                    f"📌 {_get_text('channel_label', user_id)}: <code>{channel_name}</code>\n"
                    f"{_get_text('time_interval', user_id)}: <b>{interval_text}</b>\n"
                    f"{_get_text('statistics', user_id)}\n"
                    f"{_get_text('total_requests', user_id)}: {result['total_requests']}\n"
                    f"{_get_text('filtered_requests', user_id)}: {result['filtered_requests']}\n"
                    f"{_get_text('nakrutka_requests', user_id)}: {result['nakrutka_requests']}\n"
                    f"{deducted_text}\n\n"
                    f"{stats_text}"
                )
            else:
                success_text = _get_text('unknown_error_with_message', user_id, 
                                       message=result.get('message', _get_text('unknown_error', user_id)))
            
            await callback.message.edit_text(
                success_text,
                parse_mode="HTML",
                reply_markup=create_inline_keyboard([(_get_text("back_button", user_id), f"channel|{channel_id}")])
            )
            
        except Exception as e:
            print(f"[ERROR] So'rovlarni qayta ishlashda xatolik: {e}")
            error_text = _get_text("process_requests_error", user_id)
            await callback.message.edit_text(
                error_text,
                parse_mode="HTML",
                reply_markup=create_inline_keyboard([(_get_text("back_button", user_id), f"channel|{channel_id}")])
            )
        finally:
            try:
                await client.stop()
            except:
                pass
            sessions.close()
            
    except Exception as e:
        print(f"[FATAL ERROR] {e}")
        error_text = _get_text("internal_error", user_id)
        await callback.message.edit_text(error_text, parse_mode="HTML")

@router.callback_query(F.data.startswith("cancel|"))
async def callback_back_to_channels(callback: CallbackQuery):
    if not callback.message:
        return
        
    user_id = callback.from_user.id
    
    try:
        try:
            channel_id = int(callback.data.split("|")[1])
        except (IndexError, ValueError) as e:
            logger.error(f"Invalid channel ID in callback data: {callback.data}")
            await callback.answer(_get_text("invalid_request", user_id))
            return
            
        await callback.answer(_get_text("please_wait", user_id))
        
        db = get_database()
        if not db:
            raise Exception("Database connection failed")
            
        channel_info = db.get_channel_info_by_channel_id(channel_id)
        if not channel_info:
            await callback.message.edit_text(
                _get_text("channel_not_found", user_id),
                reply_markup=create_main_keyboard(user_id)
            )
            return
        
        try:
            channel_username = getattr(channel_info, 'channel_username', None)
            if not channel_username:
                try:
                    chat_member = await callback.bot.get_chat_member(channel_info.channel_id, callback.bot.id)
                    if chat_member.status in ['administrator', 'creator']:
                        invite_link = await callback.bot.create_chat_invite_link(
                            chat_id=channel_info.channel_id,
                            creates_join_request=True
                        )
                        channel_username = f"Link: 🔗 {invite_link.invite_link}"
                    else:
                        channel_username = f"Link: https://t.me/c/{str(channel_info.channel_id)[4:]}"
                except Exception as e:
                    print(f"Error creating invite link: {e}")
                    channel_username = f"Link: https://t.me/c/{str(channel_info.channel_id)[4:]}"
            else:
                channel_username = f"Username: @{channel_username}"
            
            channel_text = _get_text(
                "channel_info_page", 
                user_id,
                channel_name=html.escape(str(getattr(channel_info, 'channel_name', 'Unknown'))),
                channel_id=getattr(channel_info, 'channel_id', 'N/A'),
                channel_username=html.escape(str(channel_username))
            )
        except Exception as e:
            print(f"Error formatting channel text: {e}")
            raise Exception(_get_text("error_formatting_info", user_id))
        
        auto_approve = getattr(channel_info, 'auto_approve_requests', False)
        log_requests = getattr(channel_info, 'log_join_requests', False)
        
        try:
            keyboard = create_check_events_keyboard(
                user_id=user_id,
                channel_id=getattr(channel_info, 'channel_id'),
                auto_approve=auto_approve,
                log_requests=log_requests
            )
        except Exception as e:
            print(f"Error creating keyboard: {e}")
            raise Exception(_get_text("error_creating_keyboard", user_id))
        
        await callback.message.edit_text(
            channel_text,
            parse_mode="HTML",
            reply_markup=keyboard
        )
        
    except Exception as e:
        print(f"Error in callback_channel for user {user_id}")
        
        try:
            error_text = _get_text("channel_error", user_id, error=str(e))
            await callback.message.edit_text(
                error_text,
                reply_markup=create_main_keyboard(user_id),
                parse_mode="HTML"
            )
        except Exception as inner_e:
            print(f"Failed to send error message: {inner_e}")
            try:
                await callback.answer(_get_text("error_occurred", user_id), show_alert=True)
            except:
                pass




@router.callback_query(F.data.startswith("confirm_events"))
async def callback_confirm_events(callback: CallbackQuery):
    user_id = callback.from_user.id
    channel_id = int(callback.data.split("|")[1])
    await show_action_type_selection(callback, channel_id, is_confirmation=True)

@router.callback_query(F.data.startswith("cancel_events"))
async def callback_cancel_events(callback: CallbackQuery):
    user_id = callback.from_user.id
    channel_id = int(callback.data.split("|")[1])
    await show_action_type_selection(callback, channel_id, is_confirmation=False)

@router.callback_query(F.data.startswith("confirm_interval"))
async def callback_confirm_interval(callback: CallbackQuery):
    user_id = callback.from_user.id
    channel_id = int(callback.data.split("|")[1])
    await show_interval_selection(callback, channel_id, is_confirmation=True)

@router.callback_query(F.data.startswith("confirm_quantity"))
async def callback_confirm_quantity(callback: CallbackQuery, state: FSMContext):
    user_id = callback.from_user.id
    channel_id = int(callback.data.split("|")[1])
    await prompt_quantity_input(callback, channel_id, is_confirmation=True, state=state)

@router.callback_query(F.data.startswith("cancel_interval"))
async def callback_cancel_interval(callback: CallbackQuery):
    user_id = callback.from_user.id
    channel_id = int(callback.data.split("|")[1])
    await show_action_type_selection(callback, channel_id, is_confirmation=False)

@router.callback_query(F.data.startswith("cancel_quantity"))
async def callback_cancel_quantity(callback: CallbackQuery, state: FSMContext):
    user_id = callback.from_user.id
    channel_id = int(callback.data.split("|")[1])
    await prompt_quantity_input(callback, channel_id, is_confirmation=False, state=state)


@router.callback_query(F.data.startswith("cancel_events"))
async def callback_cancel_events(callback: CallbackQuery):
    user_id = callback.from_user.id
    channel_id = int(callback.data.split("|")[1])
    
    await callback.answer(_get_text("canceling_event", user_id))
    await show_interval_selection(callback, channel_id, is_confirmation=False)

@router.callback_query(F.data.startswith("cancel_interval"))
async def handle_cancel_interval(callback: CallbackQuery):
    user_id = callback.from_user.id
    channel_id = int(callback.data.split("|")[1])
    
    await callback.answer(_get_text("canceled", user_id))
    
    db = get_database()
    channel = db.get_channel_info(channel_id)
    
    if channel:
        keyboard = create_check_events_keyboard(user_id, channel_id)
        await callback.message.edit_text(
            f"📌 <b>{_get_text('channel_label', user_id)}:</b> {channel.channel_name}\n"
            f"{_get_text('members_count', user_id)} {channel.member_count if hasattr(channel, 'member_count') else _get_text('unknown', user_id)}",
            parse_mode="HTML",
            reply_markup=keyboard
        )
    else:
        await callback.message.edit_text(
            _get_text("channel_not_found_error", user_id),
            reply_markup=create_inline_keyboard([(_get_text("back_button", user_id), "channels")])
        )

async def get_available_session_for_channel(channel_id: int) -> int:
    try:
        db = get_database()
        session = db.SessionLocal()
        
        active_sessions = session.query(PyrogramSession).filter(
            PyrogramSession.is_active == True
        ).all()
        
        if not active_sessions:
            print("Aktiv sessionlar topilmadi")
            return None
            
        random.shuffle(active_sessions)
        
        for pyro_session in active_sessions:
            is_used = session.query(Application).filter(
                Application.channel_id == channel_id,
                Application.session_id == pyro_session.id,
                Application.is_cancelled == False
            ).first()
            
            if not is_used:
                return pyro_session.id
        
        return active_sessions[0].id
        
    except Exception as e:
        print(f"Session topishda xatolik: {e}")
        return None
    finally:
        session.close()

async def is_session_used_in_channel(session_name: str, channel_id: int) -> bool:
    try:
        db = get_database()
        return False
        
    except Exception as e:
        print(f"Session usage tekshirishda xatolik: {e}")
        return False

async def make_admin_in_channel(session_id: int, channel_id: int, bot) -> bool:
    try:
        db = get_database()
        session = db.SessionLocal()
        
        pyrogram_session = session.query(PyrogramSession).filter(PyrogramSession.id == session_id).first()
        if not pyrogram_session:
            print(f"Session topilmadi: {session_id}")
            return False
            
        session_name = pyrogram_session.session_path.replace('.session', '')
        print(f"Session name: {session_name}")
        client = Client(session_name, API_ID, API_HASH)
        
        try:
            await client.start()
            me = await client.get_me()
            print(f"Session user: {me.id} {me.username} {me.first_name}")
            
            try:
                try:
                    member = await bot.get_chat_member(chat_id=channel_id, user_id=me.id)
                    if member.status in ["administrator", "creator"]:
                        print(f"Session allaqachon kanal {channel_id} da admin")
                        await client.stop()
                        return True
                except Exception as e:
                    print(f"Bot orqali adminlikni tekshirishda xatolik: {e}")
                    #await client.stop()
                    #return False
                
                try:
                    chat = await bot.get_chat(chat_id=channel_id)
                    invite_link = await chat.export_invite_link()
                    print(f"Got invite link: {invite_link}")
                    
                    await client.join_chat(invite_link)
                    print(f"Session {session_name} kanal {channel_id} ga qo'shildi")
                except UserAlreadyParticipant:
                    print(f"Session allaqachon kanal {channel_id} ga qo'shilgan")
                except Exception as e:
                    print(f"Invite link orqali qo'shilishda xatolik: {e}")
                    await client.stop()
                    return False
                
                admin_rights = {
                    "can_manage_chat": True,
                    "can_restrict_members": True,
                    "can_promote_members": True,
                    "can_invite_users": True
                }

                
                await bot.promote_chat_member(
                    chat_id=channel_id,
                    user_id=me.id,
                    **admin_rights
                )
                
                print(f"Session {session_name} kanal {channel_id} da admin qilindi")
                await client.stop()
                return True
                
            except Exception as e:
                print(f"Admin qilishda xatolik: {e}")
                await client.stop()
                return False
                
        except Exception as e:
            print(f"Client ishga tushirishda xatolik: {e}")
            return False
            
    except Exception as e:
        print(f"Xatolik yuz berdi: {e}")
        return False
    finally:
        session.close()

async def save_session_usage(session_name: str, channel_id: int):
    try:
        db = get_database()
        print(f"Session {session_name} kanal {channel_id} da ishlatildi")
        
    except Exception as e:
        print(f"Session usage saqlashda xatolik: {e}") 

@router.callback_query(F.data.startswith("check"))
async def callback_check(callback: CallbackQuery, bot):
    user_id = callback.from_user.id
    channel_id = int(callback.data.split("|")[1])
    
    await callback.answer(_get_text("please_wait", user_id))
    session = await get_available_session_for_channel(channel_id)

    if not session:
        no_account_text = _get_text("no_active_accounts", user_id)
        await callback.message.edit_text(no_account_text, parse_mode="HTML")
        return
    
    admin_ok = await make_admin_in_channel(session, channel_id, bot)
    
    if not admin_ok:
        error_text = _get_text("admin_add_error", user_id)
        await callback.message.edit_text(error_text, parse_mode="HTML")
        return
    
    db = get_database()
    sessions = db.SessionLocal()
    pyrogram_session = sessions.query(PyrogramSession).filter(PyrogramSession.id == session).first()
    if not pyrogram_session:
        print(f"Session topilmadi: {session}")
        return False
            
    session_name = pyrogram_session.session_path.replace('.session', '')
    print(f"Session name: {session_name}")
    client = Client(session_name, API_ID, API_HASH)
    await client.start()
    try:
        filters = {"exclude_bots": True, "exclude_scam": True, "exclude_fake": True}
        overview = await get_join_requests_with_filters(client, channel_id, filters=filters)
        stats = await get_join_requests_statistics(client, channel_id, days_back=7)
    except Exception as e:
        print(f"Xatolik yuz berdi: {e}")
        await client.stop()
        return
    await client.stop()
    
    total = overview.get("total", 0) if isinstance(overview, dict) else 0
    filtered = overview.get("filtered", 0) if isinstance(overview, dict) else 0
    try:
        db.log_join_request_stat(
            channel_id=channel_id,
            session_name=session,
            action="check",
            interval_days=0,
            totals={"total_requests": total, "filtered_requests": filtered, "result": {}}
        )
    except Exception:
        pass
    
    stats_text_lines = [
        _get_text("requests_successfully_processed", user_id),
        "",
        _get_text("statistics_total", user_id, total=total),
        _get_text("statistics_filtered", user_id, filtered=filtered)
    ]
    
    if isinstance(stats, dict) and stats.get("status") == "success":
        stats_text_lines.extend([
            "",
            _get_text("statistics_period", user_id, period=stats.get('period', 'N/A')),
            _get_text("statistics_total_in_period", user_id, count=stats.get('total_requests', 0)),
            _get_text("statistics_users", user_id, count=stats.get('total_users', 0)),
            _get_text("statistics_avg_per_user", user_id, avg=stats.get('avg_requests_per_user', 0))
        ])
    
    try:
        channel_info = db.get_channel_info_by_channel_id(channel_id)
        channel_name = channel_info.channel_name if channel_info else f"{channel_id}"
    except Exception as e:
        print(f"❌ Error getting channel info: {e}")
        channel_name = f"{channel_id}"
    
    header = _get_text("channel_info", user_id, channel_name=channel_name)
    body = "\n".join(stats_text_lines)
    
    keyboard = create_check_events_keyboard(user_id, channel_id)
    await callback.message.edit_text(
        f"{header}\n\n{body}",
        parse_mode="HTML",
        reply_markup=keyboard
    )

@router.callback_query(F.data.startswith("toggle_auto_approve"))
async def callback_toggle_auto_approve(callback: CallbackQuery):
    user_id = callback.from_user.id
    
    try:
        parts = callback.data.split("|")
        channel_id = int(parts[1])
        new_state = parts[2] == "on"
        
        db = get_database()
        session = db.SessionLocal()
        
        channel = session.query(Channel).filter(Channel.channel_id == channel_id).first()
        if not channel:
            await callback.answer("❌ Kanal topilmadi!", show_alert=True)
            return
        
        channel.auto_approve_requests = new_state
        session.commit()
        
        status_text = "✅ Yoqildi" if new_state else "❌ O'chirildi"
        await callback.answer(f"🔄 Auto approve {status_text}", show_alert=True)
        
        print(f"Auto approve toggled to: {new_state}")
        await refresh_channel_info(callback, channel_id)
        
    except Exception as e:
        print(f"Error in toggle_auto_approve: {e}")
        await callback.answer("❌ Xatolik yuz berdi!", show_alert=True)
    finally:
        session.close()

@router.callback_query(F.data.startswith("toggle_log_requests"))
async def callback_toggle_log_requests(callback: CallbackQuery):
    user_id = callback.from_user.id
    
    try:
        parts = callback.data.split("|")
        channel_id = int(parts[1])
        new_state = parts[2] == "on"
        
        db = get_database()
        session = db.SessionLocal()
        
        channel = session.query(Channel).filter(Channel.channel_id == channel_id).first()
        if not channel:
            await callback.answer("❌ Kanal topilmadi!", show_alert=True)
            return
        
        channel.log_join_requests = new_state
        session.commit()
        
        status_text = "✅ Yoqildi" if new_state else "❌ O'chirildi"
        await callback.answer(f"📝 Log join requests {status_text}", show_alert=True)
        
        print(f"Log join requests toggled to: {new_state}")
        await refresh_channel_info(callback, channel_id)
        
    except Exception as e:
        print(f"Error in toggle_log_requests: {e}")
        await callback.answer("❌ Xatolik yuz berdi!", show_alert=True)
    finally:
        session.close()

@router.callback_query(F.data.startswith("delete_channel|"))
async def callback_delete_channel(callback: CallbackQuery):
    user_id = callback.from_user.id
    
    try:
        channel_id = int(callback.data.split("|")[1])
        
        db = get_database()
        channel_info = db.get_channel_info_by_channel_id(channel_id)
        
        if not channel_info:
            await callback.answer(_get_text("channel_not_found", user_id), show_alert=True)
            return
        
        if channel_info.user_id != user_id:
            await callback.answer(_get_text("error_occurred", user_id), show_alert=True)
            return
        
        from aiogram.utils.keyboard import InlineKeyboardBuilder
        from aiogram.types import InlineKeyboardButton
        
        builder = InlineKeyboardBuilder()
        builder.add(InlineKeyboardButton(
            text=_get_text("confirm_delete", user_id),
            callback_data=f"confirm_delete_channel|{channel_id}"
        ))
        builder.add(InlineKeyboardButton(
            text=_get_text("cancel", user_id),
            callback_data=f"cancel|{channel_id}"
        ))
        
        confirm_text = _get_text("delete_channel_confirm", user_id,
                               channel_name=channel_info.channel_name,
                               channel_id=channel_info.channel_id)
        
        await callback.message.edit_text(
            confirm_text,
            parse_mode="HTML",
            reply_markup=builder.as_markup()
        )
        
    except Exception as e:
        print(f"Error in delete_channel callback: {e}")
        await callback.answer(_get_text("error_occurred", user_id), show_alert=True)

@router.callback_query(F.data.startswith("confirm_delete_channel|"))
async def callback_confirm_delete_channel(callback: CallbackQuery):
    user_id = callback.from_user.id
    
    try:
        channel_id = int(callback.data.split("|")[1])
        
        db = get_database()
        channel_info = db.get_channel_info_by_channel_id(channel_id)
        
        if not channel_info:
            await callback.answer(_get_text("channel_not_found", user_id), show_alert=True)
            return
        
        if channel_info.user_id != user_id:
            await callback.answer(_get_text("error_occurred", user_id), show_alert=True)
            return
        
        success = db.delete_channel(channel_id, user_id)
        get_user_channels = db.get_user_channels(user_id)
        if success:
            deleted_at = datetime.now().strftime("%d.%m.%Y %H:%M")
            success_text = _get_text("delete_channel_success", user_id,
                                   channel_name=channel_info.channel_name,
                                   channel_id=channel_info.channel_id,
                                   deleted_at=deleted_at)
            
            await callback.message.edit_text(
                success_text,
                parse_mode="HTML",
                reply_markup=create_channels_keyboard(get_user_channels, user_id)
            )
        else:
            error_text = _get_text("delete_channel_error", user_id, error="Unknown error")
            await callback.message.edit_text(
                error_text,
                parse_mode="HTML",
                reply_markup=create_channels_keyboard(get_user_channels, user_id)
            )
        
    except Exception as e:
        print(f"Error in confirm_delete_channel callback: {e}")
        error_text = _get_text("delete_channel_error", user_id, error=str(e))
        await callback.message.edit_text(
            error_text,
            parse_mode="HTML",
            reply_markup=create_main_keyboard(user_id)
        )

async def refresh_channel_info(callback: CallbackQuery, channel_id: int):
    try:
        user_id = callback.from_user.id
        db = get_database()
        
        channel_info = db.get_channel_info_by_channel_id(channel_id)
        if not channel_info:
            return
        
        auto_approve = getattr(channel_info, 'auto_approve_requests', False)
        log_requests = getattr(channel_info, 'log_join_requests', False)
        
        keyboard = create_check_events_keyboard(
            user_id=user_id,
            channel_id=getattr(channel_info, 'channel_id'),
            auto_approve=auto_approve,
            log_requests=log_requests
        )
        
        channel_username = getattr(channel_info, 'channel_username', None)
        if not channel_username:
            try:
                chat_member = await callback.bot.get_chat_member(channel_info.channel_id, callback.bot.id)
                if chat_member.status in ['administrator', 'creator']:
                    invite_link = await callback.bot.create_chat_invite_link(
                        chat_id=channel_info.channel_id,
                        creates_join_request=True
                    )
                    channel_username = f"Link: 🔗 {invite_link.invite_link}"
                else:
                    channel_username = f"Link: https://t.me/c/{str(channel_info.channel_id)[4:]}"
            except Exception as e:
                print(f"Error creating invite link: {e}")
                channel_username = f"Link: https://t.me/c/{str(channel_info.channel_id)[4:]}"
        else:
            channel_username = f"Username: @{channel_username}"
        
        text = _get_text(
            "channel_info_page",
            user_id,
            channel_name=html.escape(str(getattr(channel_info, 'channel_name', 'Unknown'))),
            channel_id=getattr(channel_info, 'channel_id', 'N/A'),
            channel_username=html.escape(str(channel_username))
        )
        
        try:
            await callback.message.edit_text(
                text,
                parse_mode="HTML",
                reply_markup=keyboard
            )
        except Exception as edit_error:
            print(f"Error editing message: {edit_error}")
            try:
                await callback.message.answer(
                    text,
                    parse_mode="HTML",
                    reply_markup=keyboard
                )
            except Exception as answer_error:
                print(f"Error sending new message: {answer_error}")
        
    except Exception as e:
        print(f"Error in refresh_channel_info: {e}")