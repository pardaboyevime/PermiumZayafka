from typing import Dict
from config import SUPPORTED_LANGUAGES, DEFAULT_LANGUAGE

def set_language(user_id: int, language: str) -> None:
    if language in SUPPORTED_LANGUAGES:
        try:
            from database.database import get_database
            db = get_database()
            
            debug_info = db.debug_user_language(user_id)
            print(f"Debug info before update: {debug_info}")
            
            result = db.update_user_language(user_id, language)
            if result:
                print(f"Language updated successfully for user {user_id}: {language}")
                
                debug_info_after = db.debug_user_language(user_id)
                print(f"Debug info after update: {debug_info_after}")
            else:
                print(f"Failed to update language for user {user_id}: User not found in database")
        except Exception as e:
            print(f"Error updating language in database: {e}")

def get_language(user_id: int) -> str:
    try:
        from database.database import get_database
        db = get_database()
        user = db.get_user(user_id)
        if user and user.language_code:
            print(f"Found language for user {user_id}: {user.language_code}")
            return user.language_code
        elif user:
            print(f"User {user_id} found but no language_code set")
        else:
            print(f"User {user_id} not found in database")
    except Exception as e:
        print(f"Error getting language from database: {e}")
    
    print(f"Using default language for user {user_id}: {DEFAULT_LANGUAGE}")
    return DEFAULT_LANGUAGE

def get_text(key: str, user_id: int, **kwargs) -> str:
    language = get_language(user_id)
    texts = TRANSLATIONS.get(key, {})
    text = texts.get(language, texts.get(DEFAULT_LANGUAGE, key))
    
    if kwargs:
        text = text.format(**kwargs)
    
    return text

TRANSLATIONS = {
    "start": {
        "uz": "<b>🎉 Botga hush kelibsiz!</b>\n\nBu bot orqali kanallaringizni boshqarasiz.",
        "ru": "<b>🎉 Добро пожаловать в бот!</b>\n\nС помощью этого бота вы можете управлять своими каналами.",
        "en": "<b>🎉 Welcome to the bot!</b>\n\nWith this bot you can manage your channels."
    },
    
    "cabinet": {
        "uz": "<b>🎉 Kabinetingizga hush kelibsiz!</b>\n\n💰 <b>Balanslaringiz:</b>\n💵 USD: ${balance_usd:.3f}\n💰 UZS: {balance_uzs} so'm\n₽ RUB: {balance_rub:.2f}\n\n⚠️ Hisobingizni toldirish uchun pastdagi tugmalardan foydalaning!",
        "ru": "<b>🎉 Добро пожаловать в ваш кабинет!</b>\n\n💰 <b>Ваши балансы:</b>\n💵 USD: ${balance_usd:.3f}\n💰 UZS: {balance_uzs} сум\n₽ RUB: {balance_rub:.2f}\n\n⚠️ Для пополнения счета используйте кнопки ниже!",
        "en": "<b>🎉 Welcome to your cabinet!</b>\n\n💰 <b>Your balances:</b>\n💵 USD: ${balance_usd:.3f}\n💰 UZS: {balance_uzs} som\n₽ RUB: {balance_rub:.2f}\n\n⚠️ To top up your account, use the buttons below!"
    },
    
    "channels_empty": {
        "uz": "<b>📢 Sizning kanallaringiz:</b>\n\nHozircha kanallar qo'shilmagan.\nKanal qo'shish uchun admin bilan bog'laning.",
        "ru": "<b>📢 Ваши каналы:</b>\n\nПока каналы не добавлены.\nДля добавления канала свяжитесь с администратором.",
        "en": "<b>📢 Your channels:</b>\n\nNo channels added yet.\nContact admin to add a channel."
    },
    
    "channels_list": {
        "uz": "<b>📢 Sizning kanallaringiz:</b>\n\n{channels_list}",
        "ru": "<b>📢 Ваши каналы:</b>\n\n{channels_list}",
        "en": "<b>📢 Your channels:</b>\n\n{channels_list}"
    },
    
    "manual": {
        "uz": "<b>⚠️ Ma'lumotnoma</b>\n\n➕ Bu bot orqali kanalingizga zayafkalarni yig'ishingiz va keyinroq tasdiqlashingiz mumkin.\n\n⚡ Yoki so'rov kelishi bilanoq avtomatik tasdiqlashni yoqishingiz mumkin — hammasi avtomatik bajariladi!",
        "ru": "<b>⚠️ Справка</b>\n\n➕ С помощью этого бота вы можете собирать заявки в свой канал и подтверждать их позже.\n\n⚡ Или включите авто-подтверждение — всё будет происходить автоматически!",
        "en": "<b>⚠️ Guide</b>\n\n➕ With this bot, you can collect join requests for your channel and approve them later.\n\n⚡ Or enable auto-approval — everything will be handled automatically!"
    },
    
    "developer": {
        "uz": "<b>👨‍💻 Dasturchi ma'lumotlari:</b>\n\n📱 Telegram: @{developer_username}",
        "ru": "<b>👨‍💻 Информация о разработчике:</b>\n\n📱 Telegram: @{developer_username}",
        "en": "<b>👨‍💻 Developer information:</b>\n\n📱 Telegram: @{developer_username}"
    },
    
    "topup_account": {
        "uz": "<b>✅ Yaxshi endi o'zingizga ma'qul keladigan to'lov tizimini tanlashingiz mumkun!</b>",
        "ru": "<b>✅ Хорошо, теперь вы можете выбрать подходящую платежную систему!</b>",
        "en": "<b>✅ Good, now you can choose the payment system you like!</b>"
    },
    
    "language_selection": {
        "uz": "<b>🌐 Tilni tanlang:</b>\n\nВыберите язык:\n\nSelect language:",
        "ru": "<b>🌐 Выберите язык:</b>\n\nTilni tanlang:\n\nSelect language:",
        "en": "<b>🌐 Select language:</b>\n\nTilni tanlang:\n\nВыберите язык:"
    },
    
    "language_changed": {
        "uz": "<b>✅ Til o'zgartirildi!</b>",
        "ru": "<b>✅ Язык изменен!</b>",
        "en": "<b>✅ Language changed!</b>"
    },
    
    "pricing_info": {
        "uz": "<b>💰 <b>Narxlar:</b>\n\n{pricing_tiers}\n\n💡 Ko'proq sorov uchun arzonroq narx!</b>",
        "ru": "<b>💰 <b>Цены:</b>\n\n{pricing_tiers}\n\n💡 Больше запросов - дешевле цена!</b>",
        "en": "<b>💰 <b>Pricing:</b>\n\n{pricing_tiers}\n\n💡 More requests - cheaper price!</b>"
    },
    
    "pricing_tier_format": {
        "uz": "<b>• Bitta so'rov uchun:</b>\n   💵 USD: ${price_usd:.3f}/dona\n   💰 UZS: {price_uzs} so'm/dona\n   ₽ RUB: {price_rub:.2f}/dona",
        "ru": "<b>• За один запрос:</b>\n   💵 USD: ${price_usd:.3f}/шт\n   💰 UZS: {price_uzs} сум/шт\n   ₽ RUB: {price_rub:.2f}/шт",
        "en": "<b>• Per request:</b>\n   💵 USD: ${price_usd:.3f}/piece\n   💰 UZS: {price_uzs} som/piece\n   ₽ RUB: {price_rub:.2f}/piece"
    },
    
    "pricing_tier_format_1000": {
        "uz": "<b>• 1000 ta so'rov uchun:</b>\n   💵 USD: ${price_usd_1000:.2f}\n   💰 UZS: {price_uzs_1000:.0f} so'm\n   ₽ RUB: {price_rub_1000:.2f}\n\n<b>• Bitta so'rov uchun:</b>\n   💵 USD: ${price_usd:.4f}/dona\n   💰 UZS: {price_uzs:.2f} so'm/dona\n   ₽ RUB: {price_rub:.4f}/dona",
        "ru": "<b>• За 1000 запросов:</b>\n   💵 USD: ${price_usd_1000:.2f}\n   💰 UZS: {price_uzs_1000:.0f} сум\n   ₽ RUB: {price_rub_1000:.2f}\n\n<b>• За один запрос:</b>\n   💵 USD: ${price_usd:.4f}/шт\n   💰 UZS: {price_uzs:.2f} сум/шт\n   ₽ RUB: {price_rub:.4f}/шт",
        "en": "<b>• Per 1000 requests:</b>\n   💵 USD: ${price_usd_1000:.2f}\n   💰 UZS: {price_uzs_1000:.0f} som\n   ₽ RUB: {price_rub_1000:.2f}\n\n<b>• Per request:</b>\n   💵 USD: ${price_usd:.4f}/piece\n   💰 UZS: {price_uzs:.2f} som/piece\n   ₽ RUB: {price_rub:.4f}/piece"
    },
    
    "admin_panel": {
        "uz": "<b>🔧 <b>Admin panel:</b>\n\nMavjud funksiyalar:\n📊 Statistika\n👥 Foydalanuvchilar\n📢 Broadcast\n⚙️ Sozlamalar</b>",
        "ru": "<b>🔧 <b>Панель администратора:</b>\n\nДоступные функции:\n📊 Статистика\n👥 Пользователи\n📢 Broadcast\n⚙️ Настройки</b>",
        "en": "<b>🔧 <b>Admin panel:</b>\n\nAvailable functions:\n📊 Statistics\n👥 Users\n📢 Broadcast\n⚙️ Settings</b>"
    },
    
    "detailed_stats": {
        "uz": "📊 <b>Statistika</b>\n\n📢 Kanal/Guruh ma'lumotlari:\n  • 👥 Umumiy a'zolar: {total_members}\n  • 📝 Zayafkalar: {join_requests}\n  • 💎 Premium zayafkalar: {premium_requests}\n\n🌟 Premium obunachilar:\n  • 💎 Premium a'zolar: {premium_count} ({premium_percent}%)\n\n📱 Faol obunachilar:\n  • 🟢 1 kunda online: {online_1day} ({online_1day_percent}%)\n  • 🟡 3 kunda online: {online_3days} ({online_3days_percent}%)\n  • 🟠 7 kunda online: {online_7days} ({online_7days_percent}%)\n  • 🔴 10 kunda online: {online_10days} ({online_10days_percent}%)\n\n🕰 Oxirgi tahlil: {last_analysis}",
        "ru": "📊 <b>Статистика</b>\n\n📢 Информация о канале/группе:\n  • 👥 Всего участников: {total_members}\n  • 📝 Заявки: {join_requests}\n  • 💎 Премиум заявки: {premium_requests}\n\n🌟 Премиум подписчики:\n  • 💎 Премиум участники: {premium_count} ({premium_percent}%)\n\n📱 Активные подписчики:\n  • 🟢 Онлайн за 1 день: {online_1day} ({online_1day_percent}%)\n  • 🟡 Онлайн за 3 дня: {online_3days} ({online_3days_percent}%)\n  • 🟠 Онлайн за 7 дней: {online_7days} ({online_7days_percent}%)\n  • 🔴 Онлайн за 10 дней: {online_10days} ({online_10days_percent}%)\n\n🕰 Последний анализ: {last_analysis}",
        "en": "📊 <b>Statistics</b>\n\n📢 Channel/Group information:\n  • 👥 Total members: {total_members}\n  • 📝 Join requests: {join_requests}\n  • 💎 Premium requests: {premium_requests}\n\n🌟 Premium subscribers:\n  • 💎 Premium members: {premium_count} ({premium_percent}%)\n\n📱 Active subscribers:\n  • 🟢 Online in 1 day: {online_1day} ({online_1day_percent}%)\n  • 🟡 Online in 3 days: {online_3days} ({online_3days_percent}%)\n  • 🟠 Online in 7 days: {online_7days} ({online_7days_percent}%)\n  • 🔴 Online in 10 days: {online_10days} ({online_10days_percent}%)\n\n🕰 Last analysis: {last_analysis}"
    },
    
    "channel_added_success": {
        "uz": "✅ Kanal muvaffaqiyatli qo'shildi!\n\n📢 Kanal nomi: {channel_title}\n🆔 ID: {channel_id}\n👥 Obunachilar soni: {members_count}",
        "ru": "✅ Канал успешно добавлен!\n\n📢 Название канала: {channel_title}\n🆔 ID: {channel_id}\n👥 Количество подписчиков: {members_count}",
        "en": "✅ Channel successfully added!\n\n📢 Channel name: {channel_title}\n🆔 ID: {channel_id}\n👥 Number of subscribers: {members_count}"
    },
    
    "group_added_success": {
        "uz": "✅ Guruh muvaffaqiyatli qo'shildi!\n\n📢 Guruh nomi: {group_title}\n🆔 ID: {group_id}\n👥 A'zolar soni: {members_count}",
        "ru": "✅ Группа успешно добавлена!\n\n📢 Название группы: {group_title}\n🆔 ID: {group_id}\n👥 Количество участников: {members_count}",
        "en": "✅ Group successfully added!\n\n📢 Group name: {group_title}\n🆔 ID: {group_id}\n👥 Number of members: {members_count}"
    },
    
    "channel_add_error": {
        "uz": "❌ Xatolik yuz berdi: {error}",
        "ru": "❌ Произошла ошибка: {error}",
        "en": "❌ An error occurred: {error}"
    },
    
    "delete_channel_confirm": {
        "uz": "🗑️ <b>Kanalni o'chirish</b>\n\n📢 Kanal: {channel_name}\n🆔 ID: {channel_id}\n\n❗️ Rostan ham ushbu kanalni o'chirmoqchimisiz?\n\n⚠️ Bu amalni qaytarib bo'lmaydi!",
        "ru": "🗑️ <b>Удаление канала</b>\n\n📢 Канал: {channel_name}\n🆔 ID: {channel_id}\n\n❗️ Вы действительно хотите удалить этот канал?\n\n⚠️ Это действие нельзя отменить!",
        "en": "🗑️ <b>Delete channel</b>\n\n📢 Channel: {channel_name}\n🆔 ID: {channel_id}\n\n❗️ Are you sure you want to delete this channel?\n\n⚠️ This action cannot be undone!"
    },
    
    "delete_channel_success": {
        "uz": "✅ Kanal muvaffaqiyatli o'chirildi!\n\n📢 Kanal: {channel_name}\n🆔 ID: {channel_id}\n🗑️ O'chirilgan vaqti: {deleted_at}",
        "ru": "✅ Канал успешно удален!\n\n📢 Канал: {channel_name}\n🆔 ID: {channel_id}\n🗑️ Время удаления: {deleted_at}",
        "en": "✅ Channel successfully deleted!\n\n📢 Channel: {channel_name}\n🆔 ID: {channel_id}\n🗑️ Deleted at: {deleted_at}"
    },
    
    "delete_channel_error": {
        "uz": "❌ Kanalni o'chirishda xatolik yuz berdi: {error}",
        "ru": "❌ Произошла ошибка при удалении канала: {error}",
        "en": "❌ An error occurred while deleting channel: {error}"
    },
    
    "confirm_delete": {
        "uz": "✅ Ha, o'chirish",
        "ru": "✅ Да, удалить",
        "en": "✅ Yes, delete"
    },
    
    "group_add_error": {
        "uz": "❌ Guruh qo'shishda xatolik yuz berdi: {error}",
        "ru": "❌ Произошла ошибка при добавлении группы: {error}",
        "en": "❌ An error occurred while adding group: {error}"
    },
    
    "add_channel_info": {
        "uz": "📢 Kanal qo'shish uchun pastdagi tugmani bosing va kanalingizni tanlang.\n\n⚠️ Eslatma: Siz kanalda egasi yoki admin bo'lishingiz kerak.",
        "ru": "📢 Нажмите кнопку ниже, чтобы добавить канал и выберите ваш канал.\n\n⚠️ Примечание: Вы должны быть владельцем или администратором канала.",
        "en": "📢 Click the button below to add a channel and select your channel.\n\n⚠️ Note: You must be the owner or administrator of the channel."
    },
    
    "cancel_add_channel": {
        "uz": "❌ Kanal qo'shish bekor qilindi.",
        "ru": "❌ Добавление канала отменено.",
        "en": "❌ Channel addition cancelled."
    },
    
    "cancel": {
        "uz": "❌ Bekor qilish",
        "ru": "❌ Отмена",
        "en": "❌ Cancel"
    },
    
    
    "please_wait": {
        "uz": "⏳ Biroz kuting...",
        "ru": "⏳ Подождите немного...",
        "en": "⏳ Please wait..."
    },
    
    "channel_not_found": {
        "uz": "❌ Kanal topilmadi!\n\nKanal ma'lumotlari mavjud emas yoki o'chirilgan.",
        "ru": "❌ Канал не найден!\n\nИнформация о канале отсутствует или удалена.",
        "en": "❌ Channel not found!\n\nChannel information is missing or deleted."
    },
    
    "channel_info_page": {
        "uz": "📢 <b>Kanal ma'lumotlari:</b>\n\n🏷️ Nomi: {channel_name}\n🆔 ID: {channel_id}\n🔗 {channel_username}\n\n🎯 Bu kanal uchun amallar:",
        "ru": "📢 <b>Информация о канале:</b>\n\n🏷️ Название: {channel_name}\n🆔 ID: {channel_id}\n🔗 {channel_username}\n\n🎯 Действия для этого канала:",
        "en": "📢 <b>Channel information:</b>\n\n🏷️ Name: {channel_name}\n🆔 ID: {channel_id}\n🔗 {channel_username}\n\n🎯 Actions for this channel:"
    },
    
    "channel_error": {
        "uz": "❌ <b>Xatolik yuz berdi!</b>\n\n⚠️ {error}",
        "ru": "❌ <b>Произошла ошибка!</b>\n\n⚠️ {error}",
        "en": "❌ <b>An error occurred!</b>\n\n⚠️ {error}"
    },
    
    "confirming_event": {
        "uz": "✅ Zayafka tasdiqlanmoqda...",
        "ru": "✅ Подтверждение заявки...",
        "en": "✅ Confirming event..."
    },
    
    "event_confirmed_success": {
        "uz": "✅ <b>Zayafka tasdiqlandi!</b>\n\n📢 Kanal: {channel_name}\n👤 Admin: {session}\n🎯 Status: Faol",
        "ru": "✅ <b>Заявка подтверждена!</b>\n\n📢 Канал: {channel_name}\n👤 Админ: {session}\n🎯 Статус: Активен",
        "en": "✅ <b>Event confirmed!</b>\n\n📢 Channel: {channel_name}\n👤 Admin: {session}\n🎯 Status: Active"
    },
    
    "admin_add_error": {
        "uz": "⚠️ Yangi admin qo'shishda xatolik yuzaga keldi, iltimos botimiz uchun \"Yangi admin qo'shish\" huquqini tekshiring va qayta urining.",
        "ru": "⚠️ Произошла ошибка при добавлении нового администратора, пожалуйста, проверьте права \"Добавить администратора\" для нашего бота и попробуйте снова.",
        "en": "⚠️ An error occurred while adding a new administrator, please check the \"Add Administrator\" permission for our bot and try again."
    },
    
    "no_active_accounts": {
        "uz": "❌ <b>Amaliyot bajarish uchun aktiv akkaunt mavjud emas, birozdan so'ng harakat qilib ko'ring.</b>",
        "ru": "❌ <b>Нет активных аккаунтов для выполнения операции, попробуйте позже.</b>",
        "en": "❌ <b>No active accounts available for operation, please try again later.</b>"
    },
    
    "general_error": {
        "uz": "❌ <b>Xatolik yuz berdi!</b>\n\n📢 Kanal: {channel_name}\n⚠️ {error}",
        "ru": "❌ <b>Произошла ошибка!</b>\n\n📢 Канал: {channel_name}\n⚠️ {error}",
        "en": "❌ <b>An error occurred!</b>\n\n📢 Channel: {channel_name}\n⚠️ {error}"
    },
    
    "canceling_event": {
        "uz": "🚫 Zayafka bekor qilinmoqda...",
        "ru": "🚫 Отмена заявки...",
        "en": "🚫 Canceling event..."
    },
    
    "event_canceled_success": {
        "uz": "🚫 <b>Zayafka bekor qilindi!</b>\n\n📢 Kanal: {channel_name}\n👤 Admin: {session}\n🎯 Status: Bekor qilindi",
        "ru": "🚫 <b>Заявка отменена!</b>\n\n📢 Канал: {channel_name}\n👤 Админ: {session}\n🎯 Статус: Отменено",
        "en": "🚫 <b>Event canceled!</b>\n\n📢 Channel: {channel_name}\n👤 Admin: {session}\n🎯 Status: Canceled"
    },
    
    "add_channel_page_opened": {
        "uz": "📢 Kanal qo'shish sahifasi ochildi!",
        "ru": "📢 Страница добавления канала открыта!",
        "en": "📢 Add channel page opened!"
    },
    
    "select_interval": {
        "uz": "🕒 Qaysi vaqt oralig'idagi so'rovlarni {action}ni xohlaysiz?",
        "ru": "🕒 За какой период вы хотите {action} запросы?",
        "en": "🕒 For which time period would you like to {action} requests?"
    },
    
    "interval_1_day": {
        "uz": "1 kunlik",
        "ru": "1 день",
        "en": "1 day"
    },
    
    "interval_7_days": {
        "uz": "7 kunlik",
        "ru": "7 дней",
        "en": "7 days"
    },
    
    "interval_30_days": {
        "uz": "30 kunlik",
        "ru": "30 дней",
        "en": "30 days"
    },
    
    "all_time": {
        "uz": "Barchasi",
        "ru": "Все время",
        "en": "All time"
    },
    
    "select_action_type": {
        "uz": "🔢 Qanday usulda {action}ni xohlaysiz?",
        "ru": "🔢 Как вы хотите {action}?",
        "en": "🔢 How would you like to {action}?"
    },
    
    "by_quantity": {
        "uz": "Miqdor bo'yicha",
        "ru": "По количеству",
        "en": "By quantity"
    },
    
    "by_interval": {
        "uz": "Vaqt oralig'ida",
        "ru": "По временному интервалу",
        "en": "By time interval"
    },
    
    "enter_quantity": {
        "uz": "🖊️ Iltimos, {action} sonini kiriting:",
        "ru": "🖊️ Пожалуйста, введите количество для {action}:",
        "en": "🖊️ Please enter the number of items to {action}:"
    },
    
    "invalid_quantity": {
        "uz": "❌ Noto'g'ri miqdor kiritildi. Iltimos, faqat raqam kiriting.",
        "ru": "❌ Введено неверное количество. Пожалуйста, введите только цифры.",
        "en": "❌ Invalid quantity entered. Please enter numbers only."
    },
    
    "confirm_action": {
        "uz": "tasdiqlash",
        "ru": "подтвердить",
        "en": "confirm"
    },
    
    "cancel_action": {
        "uz": "bekor qilish",
        "ru": "отменить",
        "en": "cancel"
    },
    
    "auto_approve_requests": {
        "uz": "Qo'shilish so'rovlarini avtomatik qabul qilish",
        "ru": "Автоматическое одобрение заявок на вступление",
        "en": "Auto-approve join requests"
    },
    
    "log_join_requests": {
        "uz": "Qo'shilish so'rovlarini yozib borish",
        "ru": "Логировать заявки на вступление",
        "en": "Log join requests"
    },
    
    "on": {
        "uz": "ON",
        "ru": "ВКЛ",
        "en": "ON"
    },
    
    "off": {
        "uz": "OFF",
        "ru": "ВЫКЛ",
        "en": "OFF"
    },
    
    "channel_settings": {
        "uz": "⚙️ Kanal sozlamalari",
        "ru": "⚙️ Настройки канала",
        "en": "⚙️ Channel settings"
    },
    
    "nakrutka_mode_enabled": {
        "uz": "⚠️ Nakrutka rejimi faollashtirilgan",
        "ru": "⚠️ Режим накрутки включен",
        "en": "⚠️ Nakrutka mode enabled"
    },
    "interval_days": {
        "uz": "📅 Oraliq: {days} kun",
        "ru": "📅 Интервал: {days} день",
        "en": "📅 Interval: {days} days"
    },
    "no_available_sessions": {
        "uz": "⚠️ Band qilinadigan akkaunt topilmadi. Iltimos, keyinroq qayta urinib ko'ring.",
        "ru": "⚠️ Не удалось найти свободный аккаунт. Пожалуйста, попробуйте позже.",
        "en": "⚠️ No available sessions found. Please try again later."
    },
    "error_occurred": {
        "uz": "❌ Xatolik yuz berdi. Iltimos, qaytadan urinib ko'ring.",
        "ru": "❌ Произошла ошибка. Пожалуйста, попробуйте снова.",
        "en": "❌ An error occurred. Please try again."
    },
    "request_sent": {
        "uz": "✅ <b>{} so'rovi yuborildi!</b>",
        "ru": "✅ <b>{} запрос отправлен!</b>",
        "en": "✅ <b>{} request sent!</b>"
    },
    "channel_info": {
        "uz": "📢 Kanal: {}",
        "ru": "📢 Канал: {}",
        "en": "📢 Channel: {}"
    },
    "quantity_info": {
        "uz": "🔢 Miqdor: {} ta",
        "ru": "🔢 Количество: {} шт",
        "en": "🔢 Quantity: {} items"
    },
    "request_id": {
        "uz": "🆔 So'rov ID: {}",
        "ru": "🆔 ID запроса: {}",
        "en": "🆔 Request ID: {}"
    },
    "date_format": {
        "uz": "📅 Sana: {}",
        "ru": "📅 Дата: {}",
        "en": "📅 Date: {}"
    },
    "processing_channel": {
        "uz": "⏳ Kanal qo'shilmoqda, iltimos kuting...",
        "ru": "⏳ Добавление канала, пожалуйста подождите...",
        "en": "⏳ Adding channel, please wait..."
    },
    "please_wait": {
        "uz": "⏳ Iltimos, kuting...",
        "ru": "⏳ Пожалуйста, подождите...",
        "en": "⏳ Please wait..."
    },
    "channel_not_found": {
        "uz": "⚠️ Kanal topilmadi. Iltimos, qaytadan urinib ko'ring.",
        "ru": "⚠️ Канал не найден. Пожалуйста, попробуйте снова.",
        "en": "⚠️ Channel not found. Please try again."
    },
    "channel_error": {
        "uz": "❌ Xatolik yuz berdi: {error}",
        "ru": "❌ Произошла ошибка: {error}",
        "en": "❌ An error occurred: {error}"
    },
    
    "enter_payment_amount": {
        "uz": "💸 Hisobingizga yubormoqchi bo'lgan pul miqdorini kiriting:",
        "ru": "💸 Введите сумму, которую хотите отправить на свой счет:",
        "en": "💸 Enter the amount you want to send to your account:"
    },
    
    "min_amount_notice": {
        "uz": "(Eng kam miqdor 1,000 so'm)",
        "ru": "(Минимальная сумма 1,000 сум)",
        "en": "(Minimum amount 1,000 som)"
    },
    
    "payment_info": {
        "uz": "ℹ️ To'lov ma'lumotlari bilan tanishib chiqing:",
        "ru": "ℹ️ Ознакомьтесь с платежными данными:",
        "en": "ℹ️ Review the payment information:"
    },
    
    "card_number": {
        "uz": "Karta raqam",
        "ru": "Номер карты",
        "en": "Card number"
    },
    
    "card_owner": {
        "uz": "Karta egasi",
        "ru": "Владелец карты",
        "en": "Card owner"
    },
    
    "bank": {
        "uz": "Bank",
        "ru": "Банк",
        "en": "Bank"
    },
    
    "payment_amount": {
        "uz": "To'lov miqdori",
        "ru": "Сумма платежа",
        "en": "Payment amount"
    },
    
    "payment_warning": {
        "uz": "❗️ Eslatma: {random_amount} so'm siz to'lov qilganligingizni tasdiqlash uchun\n\n❗️ To'lov ma'lumotlariga e'tiborliroq bo'ling. Ko'rsatilgan to'lov miqdorini to'lamasangiz, pullar hisobingizga tushmaydi. To'lovni 5 minut ichida qiling.",
        "ru": "❗️ Примечание: {random_amount} сум для подтверждения вашего платежа\n\n❗️ Внимательно относитесь к платежным данным. Если вы не заплатите указанную сумму платежа, деньги не поступят на ваш счет. Совершите платеж в течение 5 минут.",
        "en": "❗️ Note: {random_amount} som to confirm your payment\n\n❗️ Pay attention to payment details. If you don't pay the specified payment amount, the money won't be credited to your account. Make the payment within 5 minutes."
    },
    
    "invalid_amount": {
        "uz": "❌ Noto'g'ri miqdor! Eng kam miqdor 1,000 so'm bo'lishi kerak.",
        "ru": "❌ Неверная сумма! Минимальная сумма должна быть 1,000 сум.",
        "en": "❌ Invalid amount! Minimum amount should be 1,000 som."
    },
    
    "enter_stars_amount": {
        "uz": "Qancha stars to'lov qilmoqchisiz?",
        "ru": "Сколько звезд вы хотите заплатить?",
        "en": "How many stars do you want to pay?"
    },
    
    "stars_exchange_rate": {
        "uz": "STARS bot valyutasi bo'yicha kursni pastdagi tugma orqali bilishingiz mumkun!",
        "ru": "Вы можете узнать курс валюты STARS bot через кнопку ниже!",
        "en": "You can check the STARS bot currency rate through the button below!"
    },
    
    "enter_stars_quantity": {
        "uz": "Kerakli stars miqdorni kiriting!",
        "ru": "Введите нужное количество звезд!",
        "en": "Enter the required number of stars!"
    },
    
    "exchange_rate": {
        "uz": "📊 Valyutalar kursi",
        "ru": "📊 Курс валют",
        "en": "📊 Exchange rates"
    },
    
    "exchange_rates": {
        "uz": "Valyuta kurslari",
        "ru": "Курсы валют",
        "en": "Exchange rates"
    },
    
    "invalid_stars_amount": {
        "uz": "❌ Noto'g'ri stars miqdori! Iltimos, faqat raqam kiriting.",
        "ru": "❌ Неверное количество звезд! Пожалуйста, введите только цифры.",
        "en": "❌ Invalid stars amount! Please enter numbers only."
    },
    
    "topup_with_stars": {
        "uz": "Hisobingizni stars bilan to'ldirish uchun boshing",
        "ru": "Нажмите, чтобы пополнить счет звездами",
        "en": "Click to top up your account with stars"
    },
    
    "invoice": {
        "uz": "INVOICE",
        "ru": "СЧЕТ",
        "en": "INVOICE"
    },
    
    "payment_cancelled": {
        "uz": "❌ To'lov bekor qilindi.",
        "ru": "❌ Платеж отменен.",
        "en": "❌ Payment cancelled."
    },
    
    "payment_successful": {
        "uz": "To'lov muvaffaqiyatli amalga oshirildi!",
        "ru": "Платеж успешно выполнен!",
        "en": "Payment completed successfully!"
    },
    
    "payment_failed": {
        "uz": "❌ To'lov amalga oshirilmadi. Iltimos, qaytadan urinib ko'ring.",
        "ru": "❌ Платеж не выполнен. Пожалуйста, попробуйте снова.",
        "en": "❌ Payment failed. Please try again."
    },
    
    "payment_expired": {
        "uz": "⏰ <b>To'lov vaqti tugadi!</b>",
        "ru": "⏰ <b>Время платежа истекло!</b>",
        "en": "⏰ <b>Payment time expired!</b>"
    },
    
    "payment_expired_amount": {
        "uz": "💰 Miqdor: {} so'm",
        "ru": "💰 Сумма: {} сум",
        "en": "💰 Amount: {} som"
    },
    
    "payment_expired_id": {
        "uz": "🆔 ID: {}",
        "ru": "🆔 ID: {}",
        "en": "🆔 ID: {}"
    },
    
    "payment_expired_message": {
        "uz": "❌ To'lov amalga oshirilmadi. Yangi to'lov qilish uchun qaytadan urinib ko'ring.",
        "ru": "❌ Платеж не выполнен. Попробуйте снова для нового платежа.",
        "en": "❌ Payment was not completed. Please try again for a new payment."
    },
    
    "back_to_main": {
        "uz": "🏠 Bosh sahifa",
        "ru": "🏠 Главная страница",
        "en": "🏠 Main page"
    },
    
    "payment_time": {
        "uz": "Vaqt",
        "ru": "Время",
        "en": "Time"
    },
    
    "payment_id": {
        "uz": "ID",
        "ru": "ID",
        "en": "ID"
    },
    
    "back_to_main_success": {
        "uz": "Bosh sahifaga qaytildi!",
        "ru": "Вернулись на главную страницу!",
        "en": "Returned to main page!"
    },
    
    "action_completed": {
        "uz": "✅ <b>{} bajarildi!</b>",
        "ru": "✅ <b>{} выполнено!</b>",
        "en": "✅ <b>{} completed!</b>"
    },
    
    "channel_label": {
        "uz": "📢 Kanal",
        "ru": "📢 Канал",
        "en": "📢 Channel"
    },
    
    "interval_label": {
        "uz": "🕒 Interval",
        "ru": "🕒 Интервал",
        "en": "🕒 Interval"
    },
    
    "date_label": {
        "uz": "📅 Sana",
        "ru": "📅 Дата",
        "en": "📅 Date"
    },
    
    "requests_successfully_processed": {
        "uz": "✅ So'rovlar muvaffaqiyatli qayta ishlandi",
        "ru": "✅ Запросы успешно обработаны",
        "en": "✅ Requests successfully processed"
    },
    
    "statistics_total": {
        "uz": "Jami: {total}",
        "ru": "Всего: {total}",
        "en": "Total: {total}"
    },
    
    "statistics_filtered": {
        "uz": "Filtrlangan: {filtered}",
        "ru": "Отфильтровано: {filtered}",
        "en": "Filtered: {filtered}"
    },
    
    "statistics_period": {
        "uz": "Davr: {period}",
        "ru": "Период: {period}",
        "en": "Period: {period}"
    },
    
    "statistics_total_in_period": {
        "uz": "Jami davrda: {count}",
        "ru": "Всего за период: {count}",
        "en": "Total in period: {count}"
    },
    
    "statistics_users": {
        "uz": "Foydalanuvchilar: {count}",
        "ru": "Пользователи: {count}",
        "en": "Users: {count}"
    },
    
    "statistics_avg_per_user": {
        "uz": "Har bir foydalanuvchi uchun o'rtacha: {avg}",
        "ru": "Среднее на пользователя: {avg}",
        "en": "Avg per user: {avg}"
    },
    
    "channel_info": {
        "uz": "📢 <b>Kanal ma'lumotlari:</b> {channel_name}",
        "ru": "📢 <b>Информация о канале:</b> {channel_name}",
        "en": "📢 <b>Channel information:</b> {channel_name}"
    },
    
    "no_active_accounts": {
        "uz": "⚠️ Hech qanday faol hisob topilmadi. Iltimos, avval hisob qo'shing.",
        "ru": "⚠️ Не найдено активных аккаунтов. Пожалуйста, сначала добавьте аккаунт.",
        "en": "⚠️ No active accounts found. Please add an account first."
    },
    
    "requests_successfully": {
        "uz": "✅ <b>So'rovlar muvaffaqiyatli {}!</b>",
        "ru": "✅ <b>Запросы успешно {}!</b>",
        "en": "✅ <b>Requests successfully {}!</b>"
    },
    
    "time_interval": {
        "uz": "⏳ Vaqt oraligi",
        "ru": "⏳ Временной интервал",
        "en": "⏳ Time interval"
    },
    
    "account_label": {
        "uz": "🤖 Hisob",
        "ru": "🤖 Аккаунт",
        "en": "🤖 Account"
    },
    
    "statistics": {
        "uz": "📊 <b>Statistika:</b>",
        "ru": "📊 <b>Статистика:</b>",
        "en": "📊 <b>Statistics:</b>"
    },
    
    "total_requests": {
        "uz": "📝 Jami so'rovlar",
        "ru": "📝 Всего запросов",
        "en": "📝 Total requests"
    },
    
    "filtered_requests": {
        "uz": "✅ Filtrlangan",
        "ru": "✅ Отфильтрованные",
        "en": "✅ Filtered"
    },
    
    "nakrutka_requests": {
        "uz": "🚫 Nakrutka",
        "ru": "🚫 Накрутка",
        "en": "🚫 Nakrutka"
    },
    
    "approved_count": {
        "uz": "✅ Tasdiqlangan",
        "ru": "✅ Подтверждено",
        "en": "✅ Approved"
    },
    
    "declined_count": {
        "uz": "❌ Bekor qilingan",
        "ru": "❌ Отклонено",
        "en": "❌ Declined"
    },
    
    "error_count": {
        "uz": "❌ Xatolik",
        "ru": "❌ Ошибка",
        "en": "❌ Error"
    },
    
    "skipped_count": {
        "uz": "⏭️ O'tkazib yuborilgan",
        "ru": "⏭️ Пропущено",
        "en": "⏭️ Skipped"
    },
    
    "all_time": {
        "uz": "barcha vaqt",
        "ru": "все время",
        "en": "all time"
    },
    
    "last_days": {
        "uz": "so'nggi {} kun",
        "ru": "последние {} дней",
        "en": "last {} days"
    },
    
    "back_button": {
        "uz": "🔙 Orqaga",
        "ru": "🔙 Назад",
        "en": "🔙 Back"
    },
    
    "channel_not_found_error": {
        "uz": "❌ Kanal topilmadi",
        "ru": "❌ Канал не найден",
        "en": "❌ Channel not found"
    },
    
    "members_count": {
        "uz": "👥 <b>A'zolar:</b>",
        "ru": "👥 <b>Участники:</b>",
        "en": "👥 <b>Members:</b>"
    },
    
    "unknown": {
        "uz": "Noma'lum",
        "ru": "Неизвестно",
        "en": "Unknown"
    },
    
    "canceled": {
        "uz": "Bekor qilindi",
        "ru": "Отменено",
        "en": "Canceled"
    },
    
    "session_not_found": {
        "uz": "❌ Session topilmadi.",
        "ru": "❌ Сессия не найдена.",
        "en": "❌ Session not found."
    },
    
    "client_start_error": {
        "uz": "❌ Clientni ishga tushirib bo'lmadi.",
        "ru": "❌ Не удалось запустить клиент.",
        "en": "❌ Failed to start client."
    },
    
    "process_requests_error": {
        "uz": "❌ So'rovlarni qayta ishlashda xatolik.",
        "ru": "❌ Ошибка при обработке запросов.",
        "en": "❌ Error processing requests."
    },
    
    "internal_error": {
        "uz": "❌ Ichki tizim xatoligi yuz berdi.",
        "ru": "❌ Произошла внутренняя ошибка системы.",
        "en": "❌ An internal system error occurred."
    },
    
    "ad_message": {
        "uz": "👋 Assalomu alaykum! Kanalga qo‘shilish so‘rovingiz qabul qilindi.\n\n👉 Botdan to‘liq foydalanish uchun <b>/start</b> tugmasini bosing!",
        "ru": "👋 Здравствуйте! Ваша заявка на вступление принята.\n\n👉 Чтобы пользоваться ботом, нажмите <b>/start</b>!",
        "en": "👋 Hello! Your join request has been accepted.\n\n👉 To start using the bot, please press <b>/start</b>!"
    },
    "invalid_request": {
        "uz": "❌ Nomalum so'rov",
        "ru": "❌ Неверный запрос",
        "en": "❌ Invalid request"
    },
    "unknown_error_with_message": {
        "uz": "❌ Noma'lum xatolik: {message}",
        "ru": "❌ Неизвестная ошибка: {message}",
        "en": "❌ Unknown error: {message}"
    },
    
    "deducted_amount": {
        "uz": "Yechilgan summa",
        "ru": "Списанная сумма",
        "en": "Deducted amount"
    },
    
    "support_info": {
        "uz": "<b>🛠️ Qo‘llab-quvvatlash</b>\n\nSavollar bo‘lsa, bizga yozing: @{support_username}",
        "ru": "<b>🛠️ Поддержка</b>\n\nЕсли есть вопросы, напишите нам: @{support_username}",
        "en": "<b>🛠️ Support</b>\n\nIf you have any questions, message us: @{support_username}"
    },
    
    "processing_requests_quantity": {
        "uz": "🔍 So'rovlarni qayta ishlash boshlandi. Jami {quantity} ta so'rov qayta ishlanmoqda...",
        "ru": "🔍 Начата обработка запросов. Всего обрабатывается {quantity} запросов...",
        "en": "🔍 Started processing requests. Total of {quantity} requests being processed..."
    },
    
    "processing_requests_interval": {
        "uz": "🔍 So'rovlarni qayta ishlash boshlandi. {days} kunlik so'rovlar qayta ishlanmoqda...",
        "ru": "🔍 Обработка запросов начата. Обрабатываются заявки за последние {days} дней...",
        "en": "🔍 Processing started. Handling requests from the last {days} days..."
    },
    "processing_requests_all_time": {
        "uz": "🔍 So'rovlarni qayta ishlash boshlandi. Barcha mavjud so'rovlar qayta ishlanmoqda...",
        "ru": "🔍 Обработка запросов начата. Обрабатываются все доступные заявки...",
        "en": "🔍 Processing started. All available requests are being handled..."
    },
    
    "insufficient_balance": {
        "uz": "❌ <b>Hisobingizda yetarli mablag' mavjud emas!</b>\n\n💰 <b>Kerakli summa:</b>\n💵 USD: ${required_usd:.3f}\n💰 UZS: {required_uzs} so'm\n₽ RUB: {required_rub:.2f}\n\n💳 <b>Mavjud balans:</b>\n💵 USD: ${current_usd:.3f}\n💰 UZS: {current_uzs} so'm\n₽ RUB: {current_rub:.2f}\n\n⚠️ Iltimos, hisobingizni to'ldiring va qayta urinib ko'ring.",
        "ru": "❌ <b>На вашем счете недостаточно средств!</b>\n\n💰 <b>Требуемая сумма:</b>\n💵 USD: ${required_usd:.3f}\n💰 UZS: {required_uzs} сум\n₽ RUB: {required_rub:.2f}\n\n💳 <b>Текущий баланс:</b>\n💵 USD: ${current_usd:.3f}\n💰 UZS: {current_uzs} сум\n₽ RUB: {current_rub:.2f}\n\n⚠️ Пожалуйста, пополните счет и попробуйте снова.",
        "en": "❌ <b>Insufficient balance in your account!</b>\n\n💰 <b>Required amount:</b>\n💵 USD: ${required_usd:.3f}\n💰 UZS: {required_uzs} som\n₽ RUB: {required_rub:.2f}\n\n💳 <b>Current balance:</b>\n💵 USD: ${current_usd:.3f}\n💰 UZS: {current_uzs} som\n₽ RUB: {current_rub:.2f}\n\n⚠️ Please top up your account and try again."
    },
    
    "no_requests_found": {
        "uz": "❌ <b>So'rovlar topilmadi!</b>\n\nBu kanalda hozircha qo'shilish so'rovlari mavjud emas.",
        "ru": "❌ <b>Заявки не найдены!</b>\n\nВ этом канале пока нет заявок на вступление.",
        "en": "❌ <b>No requests found!</b>\n\nThere are no join requests in this channel at the moment."
    },
    
    "admin_pricing_menu": {
        "uz": "💰 <b>Narxlar boshqaruvi</b>\n\nNarxlar bilan ishlash uchun pastdagi tugmalardan foydalaning.",
        "ru": "💰 <b>Управление ценами</b>\n\nИспользуйте кнопки ниже для работы с ценами.",
        "en": "💰 <b>Pricing Management</b>\n\nUse the buttons below to manage pricing."
    },
    
    "admin_stars_pricing_menu": {
        "uz": "⭐ <b>Stars narxlari boshqaruvi</b>\n\nStars narxlari bilan ishlash uchun pastdagi tugmalardan foydalaning.",
        "ru": "⭐ <b>Управление ценами на звезды</b>\n\nИспользуйте кнопки ниже для работы с ценами на звезды.",
        "en": "⭐ <b>Stars Pricing Management</b>\n\nUse the buttons below to manage stars pricing."
    },
    

    
    "enter_price_usd_1000": {
        "uz": "💵 USD narxini kiriting (1000 ta so'rov uchun):",
        "ru": "💵 Введите цену в USD (за 1000 запросов):",
        "en": "💵 Enter USD price (per 1000 requests):"
    },
    
    "enter_price_uzs_1000": {
        "uz": "💰 UZS narxini kiriting (1000 ta so'rov uchun):",
        "ru": "💰 Введите цену в UZS (за 1000 запросов):",
        "en": "💰 Enter UZS price (per 1000 requests):"
    },
    
    "enter_price_rub_1000": {
        "uz": "₽ RUB narxini kiriting (1000 ta so'rov uchun):",
        "ru": "₽ Введите цену в RUB (за 1000 запросов):",
        "en": "₽ Enter RUB price (per 1000 requests):"
    },
    
    "enter_description": {
        "uz": "📝 Tavsifni kiriting (ixtiyoriy):",
        "ru": "📝 Введите описание (необязательно):",
        "en": "📝 Enter description (optional):"
    },
    
    "pricing_tier_added": {
        "uz": "✅ Narx muvaffaqiyatli qo'shildi!",
        "ru": "✅ Цена успешно добавлена!",
        "en": "✅ Price successfully added!"
    },
    
    "no_pricing_tiers": {
        "uz": "❌ Hozircha narxlar qo'shilmagan.",
        "ru": "❌ Пока цены не добавлены.",
        "en": "❌ No pricing tiers added yet."
    },
    
    "pricing_tiers_list": {
        "uz": "💰 <b>Mavjud narxlar:</b>",
        "ru": "💰 <b>Доступные цены:</b>",
        "en": "💰 <b>Available pricing:</b>"
    },
    
    "enter_stars_price_usd": {
        "uz": "💵 Stars uchun USD narxini kiriting:",
        "ru": "💵 Введите цену в USD для звезд:",
        "en": "💵 Enter USD price for stars:"
    },
    
    "enter_stars_price_uzs": {
        "uz": "💰 Stars uchun UZS narxini kiriting:",
        "ru": "💰 Введите цену в UZS для звезд:",
        "en": "💰 Enter UZS price for stars:"
    },
    
    "enter_stars_price_rub": {
        "uz": "₽ Stars uchun RUB narxini kiriting:",
        "ru": "₽ Введите цену в RUB для звезд:",
        "en": "₽ Enter RUB price for stars:"
    },
    
    "no_stars_pricing": {
        "uz": "❌ Stars narxlari hali o'rnatilmagan.",
        "ru": "❌ Цены на звезды еще не установлены.",
        "en": "❌ Stars pricing not set yet."
    },
    
    "stars_pricing_info": {
        "uz": "⭐ <b>Stars narxlari:</b>",
        "ru": "⭐ <b>Цены на звезды:</b>",
        "en": "⭐ <b>Stars pricing:</b>"
    },
    
    "stars_pricing_updated": {
        "uz": "✅ Stars narxlari muvaffaqiyatli yangilandi!",
        "ru": "✅ Цены на звезды успешно обновлены!",
        "en": "✅ Stars pricing successfully updated!"
    },
    
    "invalid_number": {
        "uz": "❌ Noto'g'ri raqam kiritildi. Iltimos, faqat raqam kiriting.",
        "ru": "❌ Введено неверное число. Пожалуйста, введите только цифры.",
        "en": "❌ Invalid number entered. Please enter numbers only."
    },
    
    "error_adding_pricing": {
        "uz": "❌ Narx qo'shishda xatolik: {error}",
        "ru": "❌ Ошибка при добавлении цены: {error}",
        "en": "❌ Error adding pricing: {error}"
    },
    
    "error_viewing_pricing": {
        "uz": "❌ Narxlarni ko'rishda xatolik: {error}",
        "ru": "❌ Ошибка при просмотре цен: {error}",
        "en": "❌ Error viewing pricing: {error}"
    },
    
    "pricing_already_exists": {
        "uz": "❌ Narx allaqachon mavjud. Avval mavjud narxni o'chiring yoki tahrirlang.",
        "ru": "❌ Цена уже существует. Сначала удалите или отредактируйте существующую цену.",
        "en": "❌ Pricing already exists. First delete or edit the existing pricing."
    },
    
    "error_editing_pricing": {
        "uz": "❌ Narxni tahrirlashda xatolik: {error}",
        "ru": "❌ Ошибка при редактировании цены: {error}",
        "en": "❌ Error editing pricing: {error}"
    },
    
    "pricing_tier_not_found": {
        "uz": "❌ Narx topilmadi.",
        "ru": "❌ Цена не найдена.",
        "en": "❌ Pricing not found."
    },
    
    "error_updating_pricing": {
        "uz": "❌ Narxni yangilashda xatolik: {error}",
        "ru": "❌ Ошибка при обновлении цены: {error}",
        "en": "❌ Error updating pricing: {error}"
    },
    
    "pricing_tier_deleted": {
        "uz": "✅ Narx muvaffaqiyatli o'chirildi!",
        "ru": "✅ Цена успешно удалена!",
        "en": "✅ Pricing successfully deleted!"
    },
    
    "error_deleting_pricing": {
        "uz": "❌ Narxni o'chirishda xatolik: {error}",
        "ru": "❌ Ошибка при удалении цены: {error}",
        "en": "❌ Error deleting pricing: {error}"
    },
    
    "error_updating_stars_pricing": {
        "uz": "❌ Stars narxini yangilashda xatolik: {error}",
        "ru": "❌ Ошибка при обновлении цен на звезды: {error}",
        "en": "❌ Error updating stars pricing: {error}"
    },
    
    "error_viewing_stars_pricing": {
        "uz": "❌ Stars narxini ko'rishda xatolik: {error}",
        "ru": "❌ Ошибка при просмотре цен на звезды: {error}",
        "en": "❌ Error viewing stars pricing: {error}"
    },
    

}