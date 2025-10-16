from aiogram import Router, F
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from locales.translations import get_text
from functions.keyboards import create_admin_keyboard
from database.database import get_database
from config import ADMIN_ID
from datetime import datetime, timedelta

router = Router()

def create_stats_keyboard(user_id: int) -> InlineKeyboardMarkup:
    keyboard = [
        [
            InlineKeyboardButton(text="📊 Umumiy statistika", callback_data="stats_general"),
            InlineKeyboardButton(text="👥 Foydalanuvchilar", callback_data="stats_users")
        ],
        [
            InlineKeyboardButton(text="📢 Kanallar/Guruhlar", callback_data="stats_channels"),
            InlineKeyboardButton(text="💰 Moliyaviy", callback_data="stats_financial")
        ],
        [
            InlineKeyboardButton(text="📈 Faollik", callback_data="stats_activity"),
            InlineKeyboardButton(text="🔄 Yangilash", callback_data="admin_stats")
        ],
        [
            InlineKeyboardButton(text="🔙 Orqaga", callback_data="admin_back")
        ]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)

@router.callback_query(F.data == "admin_stats")
async def callback_admin_stats(callback: CallbackQuery):
    if callback.from_user.id != ADMIN_ID:
        return
    
    user_id = callback.from_user.id
    await callback.answer("Statistika sahifasi ochildi!")
    
    db = get_database()
    
    total_users = len(db.get_all_users())
    total_channels = sum(len(db.get_user_channels(user.user_id)) for user in db.get_all_users())
    
    today = datetime.now().date()
    today_users = 0
    for user in db.get_all_users():
        if user.created_at and user.created_at.date() == today:
            today_users += 1
    
    total_balances = {'USD': 0.0, 'UZS': 0.0, 'RUB': 0.0}
    for user in db.get_all_users():
        balances = db.get_user_all_balances(user.user_id)
        total_balances['USD'] += balances['USD']
        total_balances['UZS'] += balances['UZS']
        total_balances['RUB'] += balances['RUB']
    
    stats_text = f"""
📊 <b>Bot statistikasi:</b>

👥 <b>Foydalanuvchilar:</b>
   • Jami: {total_users}
   • Bugun qo'shilgan: {today_users}

📢 <b>Kontent:</b>
   • Jami kanallar/guruhlar: {total_channels}

💰 <b>Moliyaviy:</b>
   • 💵 USD: ${total_balances['USD']:.3f}
   • 💰 UZS: {total_balances['UZS']:,.0f} so'm
   • ₽ RUB: {total_balances['RUB']:.2f}

📈 <b>Bugungi faollik:</b>
   • Yangi foydalanuvchilar: {today_users}
   • O'rtacha balans: ${total_balances['USD']/total_users:.3f} USD
    """
    
    await callback.message.edit_text(
        stats_text,
        parse_mode="HTML",
        reply_markup=create_stats_keyboard(user_id)
    )

@router.callback_query(F.data == "stats_general")
async def callback_stats_general(callback: CallbackQuery):
    if callback.from_user.id != ADMIN_ID:
        return
    
    user_id = callback.from_user.id
    await callback.answer("Umumiy statistika yuklanmoqda...")
    
    db = get_database()
    
    total_users = len(db.get_all_users())
    
    week_ago = datetime.now() - timedelta(days=7)
    week_users = 0
    for user in db.get_all_users():
        if user.created_at and user.created_at >= week_ago:
            week_users += 1
    
    month_ago = datetime.now() - timedelta(days=30)
    month_users = 0
    for user in db.get_all_users():
        if user.created_at and user.created_at >= month_ago:
            month_users += 1
    
    channels_count = 0
    groups_count = 0
    for user in db.get_all_users():
        user_channels = db.get_user_channels(user.user_id)
        for channel in user_channels:
            if hasattr(channel, 'chat_type'):
                if channel.chat_type == 'channel':
                    channels_count += 1
                elif channel.chat_type == 'group':
                    groups_count += 1
            else:
                channels_count += 1
    
    stats_text = f"""
📊 <b>Umumiy statistika:</b>

👥 <b>Foydalanuvchilar:</b>
   • Jami: {total_users}
   • Oxirgi 7 kun: {week_users}
   • Oxirgi 30 kun: {month_users}
   • O'rtacha kunlik: {week_users/7:.1f}

📢 <b>Kontent:</b>
   • Kanallar: {channels_count}
   • Guruhlar: {groups_count}
   • Jami: {channels_count + groups_count}

📈 <b>O'sish:</b>
   • Haftalik: {week_users} foydalanuvchi
   • Oylik: {month_users} foydalanuvchi
   • O'rtacha kunlik o'sish: {week_users/7:.1f}
    """
    
    await callback.message.edit_text(
        stats_text,
        parse_mode="HTML",
        reply_markup=create_stats_keyboard(user_id)
    )

@router.callback_query(F.data == "stats_users")
async def callback_stats_users(callback: CallbackQuery):
    if callback.from_user.id != ADMIN_ID:
        return
    
    user_id = callback.from_user.id
    await callback.answer("Foydalanuvchilar statistikasi yuklanmoqda...")
    
    db = get_database()
    
    users = db.get_all_users()
    
    users_with_channels = 0
    users_with_balance = 0
    total_balance_usd = 0
    
    for user in users:
        user_channels = db.get_user_channels(user.user_id)
        if user_channels:
            users_with_channels += 1
        
        balances = db.get_user_all_balances(user.user_id)
        if balances['USD'] > 0 or balances['UZS'] > 0 or balances['RUB'] > 0:
            users_with_balance += 1
            total_balance_usd += balances['USD']
    
    recent_users = sorted(users, key=lambda x: x.created_at, reverse=True)[:10]
    
    stats_text = f"""
👥 <b>Foydalanuvchilar statistikasi:</b>

📊 <b>Umumiy:</b>
   • Jami foydalanuvchilar: {len(users)}
   • Kanallari bor: {users_with_channels}
   • Balansi bor: {users_with_balance}
   • O'rtacha balans: ${total_balance_usd/len(users):.3f} USD

📅 <b>Oxirgi 10 foydalanuvchi:</b>
"""
    
    for i, user in enumerate(recent_users, 1):
        created_date = user.created_at.strftime("%d.%m.%Y") if user.created_at else "N/A"
        stats_text += f"   {i}. {user.first_name} (@{user.username or 'N/A'}) - {created_date}\n"
    
    await callback.message.edit_text(
        stats_text,
        parse_mode="HTML",
        reply_markup=create_stats_keyboard(user_id)
    )

@router.callback_query(F.data == "stats_channels")
async def callback_stats_channels(callback: CallbackQuery):
    if callback.from_user.id != ADMIN_ID:
        return
    
    user_id = callback.from_user.id
    await callback.answer("Kanallar statistikasi yuklanmoqda...")
    
    db = get_database()
    
    all_channels = []
    channels_count = 0
    groups_count = 0
    
    for user in db.get_all_users():
        user_channels = db.get_user_channels(user.user_id)
        for channel in user_channels:
            all_channels.append(channel)
            if hasattr(channel, 'chat_type'):
                if channel.chat_type == 'channel':
                    channels_count += 1
                elif channel.chat_type == 'group':
                    groups_count += 1
            else:
                channels_count += 1
    
    recent_channels = sorted(all_channels, key=lambda x: x.created_at, reverse=True)[:10]
    
    stats_text = f"""
📢 <b>Kanallar va guruhlar statistikasi:</b>

📊 <b>Umumiy:</b>
   • Jami: {len(all_channels)}
   • Kanallar: {channels_count}
   • Guruhlar: {groups_count}

📅 <b>Oxirgi 10 qo'shilgan:</b>
"""
    
    for i, channel in enumerate(recent_channels, 1):
        created_date = channel.created_at.strftime("%d.%m.%Y") if channel.created_at else "N/A"
        chat_type = getattr(channel, 'chat_type', 'channel')
        stats_text += f"   {i}. {channel.channel_name} ({chat_type}) - {created_date}\n"
    
    await callback.message.edit_text(
        stats_text,
        parse_mode="HTML",
        reply_markup=create_stats_keyboard(user_id)
    )

@router.callback_query(F.data == "stats_financial")
async def callback_stats_financial(callback: CallbackQuery):
    if callback.from_user.id != ADMIN_ID:
        return
    
    user_id = callback.from_user.id
    await callback.answer("Moliyaviy statistika yuklanmoqda...")
    
    db = get_database()
    
    total_balances = {'USD': 0.0, 'UZS': 0.0, 'RUB': 0.0}
    users_with_balance = 0
    max_balance_user = None
    max_balance = 0
    
    for user in db.get_all_users():
        balances = db.get_user_all_balances(user.user_id)
        total_balances['USD'] += balances['USD']
        total_balances['UZS'] += balances['UZS']
        total_balances['RUB'] += balances['RUB']
        
        if balances['USD'] > 0 or balances['UZS'] > 0 or balances['RUB'] > 0:
            users_with_balance += 1
            
            if balances['USD'] > max_balance:
                max_balance = balances['USD']
                max_balance_user = user
    
    total_users = len(db.get_all_users())
    avg_balance_usd = total_balances['USD'] / total_users if total_users > 0 else 0
    avg_balance_uzs = total_balances['UZS'] / total_users if total_users > 0 else 0
    avg_balance_rub = total_balances['RUB'] / total_users if total_users > 0 else 0
    
    stats_text = f"""
💰 <b>Moliyaviy statistika:</b>

📊 <b>Jami balanslar:</b>
   • 💵 USD: ${total_balances['USD']:.3f}
   • 💰 UZS: {total_balances['UZS']:,.0f} so'm
   • ₽ RUB: {total_balances['RUB']:.2f}

📈 <b>O'rtacha balanslar:</b>
   • 💵 USD: ${avg_balance_usd:.3f}
   • 💰 UZS: {avg_balance_uzs:,.0f} so'm
   • ₽ RUB: {avg_balance_rub:.2f}

👥 <b>Foydalanuvchilar:</b>
   • Balansi bor: {users_with_balance}
   • Balansi yo'q: {total_users - users_with_balance}

🏆 <b>Eng yuqori balans:</b>
"""
    
    if max_balance_user:
        stats_text += f"   • {max_balance_user.first_name} (@{max_balance_user.username or 'N/A'}) - ${max_balance:.3f} USD"
    else:
        stats_text += "   • Ma'lumot yo'q"
    
    await callback.message.edit_text(
        stats_text,
        parse_mode="HTML",
        reply_markup=create_stats_keyboard(user_id)
    )

@router.callback_query(F.data == "stats_activity")
async def callback_stats_activity(callback: CallbackQuery):
    if callback.from_user.id != ADMIN_ID:
        return
    
    user_id = callback.from_user.id
    await callback.answer("Faollik statistikasi yuklanmoqda...")
    
    db = get_database()
    
    today = datetime.now().date()
    week_ago = datetime.now() - timedelta(days=7)
    month_ago = datetime.now() - timedelta(days=30)
    
    today_users = 0
    week_users = 0
    month_users = 0
    
    for user in db.get_all_users():
        if user.created_at:
            if user.created_at.date() == today:
                today_users += 1
            if user.created_at >= week_ago:
                week_users += 1
            if user.created_at >= month_ago:
                month_users += 1
    

    daily_growth = week_users / 7 if week_users > 0 else 0
    weekly_growth = month_users / 4 if month_users > 0 else 0
    
    stats_text = f"""
📈 <b>Faollik statistikasi:</b>

📅 <b>Bugungi faollik:</b>
   • Yangi foydalanuvchilar: {today_users}
   • O'rtacha kunlik: {daily_growth:.1f}

📊 <b>Haftalik faollik:</b>
   • Yangi foydalanuvchilar: {week_users}
   • O'rtacha kunlik o'sish: {daily_growth:.1f}

📈 <b>Oylik faollik:</b>
   • Yangi foydalanuvchilar: {month_users}
   • O'rtacha haftalik o'sish: {weekly_growth:.1f}

📊 <b>O'sish statistikasi:</b>
   • Kunlik o'sish: {daily_growth:.1f} foydalanuvchi
   • Haftalik o'sish: {weekly_growth:.1f} foydalanuvchi
   • Oylik o'sish: {month_users} foydalanuvchi
    """
    
    await callback.message.edit_text(
        stats_text,
        parse_mode="HTML",
        reply_markup=create_stats_keyboard(user_id)
    ) 