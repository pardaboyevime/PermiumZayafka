from datetime import datetime
from typing import Dict, Any

def format_date(date: datetime) -> str:
    return date.strftime("%d.%m.%Y %H:%M")

def get_user_stats(user_data: Dict[str, Any]) -> Dict[str, int]:
    return {
        "channels_count": 0,
        "applications_count": 0,
        "approved_count": 0,
        "rejected_count": 0
    }

def format_user_info(user) -> str:
    return f"""
👤 **Foydalanuvchi ma'lumotlari:**
📛 Ism: {user.first_name}
📝 Familiya: {user.last_name or "Ko'rsatilmagan"}
🆔 Username: @{user.username or "Ko'rsatilmagan"}
🆔 User ID: {user.id}
📅 Ro'yxatdan o'tgan: {format_date(user.created_at)}
🌐 Til: {user.language_code or "Noma'lum"}
    """

def format_channel_info(channel: Dict[str, Any]) -> str:
    return f"""
📢 **Kanal ma'lumotlari:**
📛 Nomi: {channel['channel_name']}
🆔 Username: @{channel['channel_username'] or "Ko'rsatilmagan"}
🆔 ID: {channel['channel_id'] or "Ko'rsatilmagan"}
📅 Qo'shilgan: {format_date(channel['created_at'])}
✅ Holati: {'Faol' if channel['is_active'] else 'Nofaol'}
    """

def format_application_info(app: Dict[str, Any]) -> str:
    status_emoji = {
        'pending': '⏳',
        'approved': '✅',
        'rejected': '❌'
    }
    
    return f"""
📝 **Ariza ma'lumotlari:**
🆔 ID: {app['id']}
👤 Foydalanuvchi: {app['user_id']}
📢 Kanal: {app['channel_id']}
📅 Yuborilgan: {format_date(app['created_at'])}
{status_emoji.get(app['status'], '❓')} Holati: {app['status']}
📄 Matn: {app['message_text'][:100]}{'...' if len(app['message_text']) > 100 else ''}
    """ 