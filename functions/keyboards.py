from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton, KeyboardButtonRequestChat
from locales.translations import get_language

def get_button_text(key: str, user_id: int) -> str:
    language = get_language(user_id)
    button_texts = {
        "channels": {
            "uz": "📢 Kanallaringiz",
            "ru": "📢 Ваши каналы",
            "en": "📢 Your channels"
        },
        "cabinet": {
            "uz": "👤 Kabinetingiz",
            "ru": "👤 Ваш кабинет",
            "en": "👤 Your cabinet"
        },
        "manual": {
            "uz": "📁 Qo'llanma",
            "ru": "📁 Руководство",
            "en": "📁 Manual"
        },
        "developer": {
            "uz": "👨‍💻 Dasturchi",
            "ru": "👨‍💻 Разработчик",
            "en": "👨‍💻 Developer"
        },
        "support": {
            "uz": "🛠️ Qo‘llab-quvvatlash",
            "ru": "🛠️ Поддержка",
            "en": "🛠️ Support"
        },
        "add_channel": {
            "uz": "➕ Kanal qo'shish",
            "ru": "➕ Добавить канал",
            "en": "➕ Add channel"
        },
        "back": {
            "uz": "🔙 Orqaga",
            "ru": "🔙 Назад",
            "en": "🔙 Back"
        },
        "topup_account": {
            "uz": "📤 Hisobni to'ldirish",
            "ru": "📤 Пополнить счет",
            "en": "📤 Top up account"
        },
        "stars_payment": {
            "uz": "⭐ STARS | AUTO",
            "ru": "⭐ STARS | AUTO",
            "en": "⭐ STARS | AUTO"
        },
        "humo_uzcard_payment": {
            "uz": "💳 HUMO ? UZCARD | AUTO",
            "ru": "💳 HUMO ? UZCARD | AUTO",
            "en": "💳 HUMO ? UZCARD | AUTO"
        },
        "cancel_payment": {
            "uz": "❌ Bekor qilish",
            "ru": "❌ Отмена",
            "en": "❌ Cancel"
        },
        "cancel": {
            "uz": "❌ Bekor qilish",
            "ru": "❌ Отмена",
            "en": "❌ Cancel"
        },
        "back_to_main": {
            "uz": "⬅️ Ortga qaytish",
            "ru": "⬅️ Вернуться назад",
            "en": "⬅️ Go back"
        },
        "pricing": {
            "uz": "💰 Narxlar",
            "ru": "💰 Цены",
            "en": "💰 Pricing"
        },
        "pricing_web": {
            "uz": "📊 Narxlarni ko'rish",
            "ru": "📊 Посмотреть цены",
            "en": "📊 View prices"
        },
        "language_uz": {
            "uz": "🇺🇿 O'zbekcha",
            "ru": "🇺🇿 O'zbekcha",
            "en": "🇺🇿 O'zbekcha"
        },
        "language_ru": {
            "uz": "🇷🇺 Русский",
            "ru": "🇷🇺 Русский",
            "en": "🇷🇺 Русский"
        },
        "language_en": {
            "uz": "🇺🇸 English",
            "ru": "🇺🇸 English",
            "en": "🇺🇸 English"
        },
        "select_channel": {
            "uz": "📢 Kanal tanlash",
            "ru": "📢 Выбрать канал",
            "en": "📢 Select channel"
        },
        "select_group": {
            "uz": "📢 Guruh tanlash",
            "ru": "📢 Выбрать группу",
            "en": "📢 Select group"
        },
        "confirm_events": {
            "uz": "📣 Zayafkalarni Tasdiqlash",
            "ru": "📣 Подтвердить мероприятия",
            "en": "📣 Confirm events"
        },
        "cancel_events": {
            "uz": "🚫 Zayafkalarni bekor qilish",
            "ru": "🚫 Отменить мероприятия",
            "en": "🚫 Cancel events"
        },
        "language": {
            "uz": "🌐 Til",
            "ru": "🌐 Язык",
            "en": "🌐 Language"
        },
        "check": {
            "uz": "🔍 Tekshirish",
            "ru": "🔍 Проверить",
            "en": "🔍 Check"
        },
        "auto_approve_requests": {
            "uz": "Avtomatik tasdiqlash",
            "ru": "Автоподтверждение",
            "en": "Auto-approve"
        },
        "log_join_requests": {
            "uz": "So'rovlarni saqlash",
            "ru": "Сохранять запросы",
            "en": "Save requests"
        },
        "by_quantity": {
            "uz": "Miqdor bo'yicha",
            "ru": "По количеству",
            "en": "By quantity"
        },
        "by_interval": {
            "uz": "Vaqt oralig'ida",
            "ru": "По интервалу",
            "en": "By interval"
        },
        "on": {
            "uz": "Yoniq",
            "ru": "Вкл",
            "en": "On"
        },
        "off": {
            "uz": "O'chiq",
            "ru": "Выкл",
            "en": "Off"
        },
        "interval_1_day": {
            "uz": "1 kun",
            "ru": "1 день",
            "en": "1 day"
        },
        "interval_7_days": {
            "uz": "7 kun",
            "ru": "7 дней",
            "en": "7 days"
        },
        "interval_30_days": {
            "uz": "30 kun",
            "ru": "30 дней",
            "en": "30 days"
        },
        "all_time": {
            "uz": "Barcha vaqt",
            "ru": "Все время",
            "en": "All time"
        },
        "select_interval": {
            "uz": "Vaqt oralig'ini tanlang",
            "ru": "Выберите интервал",
            "en": "Select interval"
        },
        "delete_channel": {
            "uz": "🗑️ Kanalni o'chirish",
            "ru": "🗑️ Удалить канал",
            "en": "🗑️ Delete channel"
        }
    }
    
    texts = button_texts.get(key, {})
    return texts.get(language, texts.get("uz", key))

"""
[
                InlineKeyboardButton(text=get_button_text("confirm_events", user_id), callback_data="confirm_events"),
                InlineKeyboardButton(text=get_button_text("cancel_events", user_id), callback_data="cancel_events")
            ],
            
                InlineKeyboardButton(text=get_button_text("pricing", user_id), callback_data="pricing")
"""

def create_main_keyboard(user_id: int) -> InlineKeyboardMarkup:
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text=get_button_text("channels", user_id), callback_data="channels"),
                InlineKeyboardButton(text=get_button_text("cabinet", user_id), callback_data="cabinet")
            ],
            [
                InlineKeyboardButton(text=get_button_text("manual", user_id), callback_data="manual"),
                InlineKeyboardButton(text=get_button_text("language", user_id), callback_data="language")
            ],
            [
                InlineKeyboardButton(text=get_button_text("support", user_id), callback_data="support")
            ]
        ]
    )
    return keyboard

def create_back_to_main_keyboard(user_id: int) -> InlineKeyboardMarkup:
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text=get_button_text("back_to_main", user_id), callback_data="back")
            ]
        ]
    )
    return keyboard

def create_admin_keyboard(user_id: int) -> InlineKeyboardMarkup:
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="📊 Statistika", callback_data="admin_stats"),
                InlineKeyboardButton(text="👥 Foydalanuvchilar", callback_data="admin_users")
            ],
            [
                InlineKeyboardButton(text="📢 Broadcast", callback_data="admin_broadcast"),
                InlineKeyboardButton(text="⚙️ Sozlamalar", callback_data="admin_settings")
            ],
            [
                InlineKeyboardButton(text="💰 Narxlar", callback_data="admin_pricing"),
                InlineKeyboardButton(text="⭐ Stars narxlari", callback_data="admin_stars_pricing")
            ],
            [
                InlineKeyboardButton(text="💳 Balans boshqaruvi", callback_data="admin_balance_manager")
            ],
            [
                InlineKeyboardButton(text="🔹 To'lov tekshiruvchi", callback_data="add_payment_checker"),
                InlineKeyboardButton(text="👁️ Tekshiruvchini ko'rish", callback_data="view_payment_checkers")
            ],
            [
                InlineKeyboardButton(text="🔄 Monitor qayta ishga tushirish", callback_data="restart_payment_monitor")
            ],
            [
                InlineKeyboardButton(text=get_button_text("back", user_id), callback_data="back")
            ]
        ]
    )
    return keyboard

def create_channels_keyboard(channels: list, user_id: int) -> InlineKeyboardMarkup:
    keyboard_buttons = []
    for ch in channels:
        print(vars(ch))
    
    channels_per_row = 5
    for i in range(0, len(channels), channels_per_row):
        row = []
        for j in range(channels_per_row):
            if i + j < len(channels):
                channel = channels[i + j]
                row.append(InlineKeyboardButton(
                    text=f"{i + j + 1}",  
                    callback_data=f"channel_{channel.id}"
                ))
        if row:
            keyboard_buttons.append(row)
    
    keyboard_buttons.append([
        InlineKeyboardButton(text=get_button_text("add_channel", user_id), callback_data="add_channel"),
        InlineKeyboardButton(text=get_button_text("back", user_id), callback_data="back")
    ])
    
    return InlineKeyboardMarkup(inline_keyboard=keyboard_buttons)

def create_confirm_events_keyboard(channels: list, user_id: int) -> InlineKeyboardMarkup:
    keyboard_buttons = []
    
    channels_per_row = 5
    for i in range(0, len(channels), channels_per_row):
        row = []
        for j in range(channels_per_row):
            if i + j < len(channels):
                channel = channels[i + j]
                row.append(InlineKeyboardButton(
                    text=f"{i + j + 1}",  
                    callback_data=f"confirm_channel_{channel.id}"
                ))
        if row:
            keyboard_buttons.append(row)
    
    keyboard_buttons.append([
        InlineKeyboardButton(text=get_button_text("back", user_id), callback_data="back")
    ])
    
    return InlineKeyboardMarkup(inline_keyboard=keyboard_buttons)

def create_cancel_events_keyboard(channels: list, user_id: int) -> InlineKeyboardMarkup:
    keyboard_buttons = []
    
    channels_per_row = 5
    for i in range(0, len(channels), channels_per_row):
        row = []
        for j in range(channels_per_row):
            if i + j < len(channels):
                channel = channels[i + j]
                row.append(InlineKeyboardButton(
                    text=f"{i + j + 1}",  
                    callback_data=f"cancel_channel_{channel.id}"
                ))
        if row:
            keyboard_buttons.append(row)
    
    keyboard_buttons.append([
        InlineKeyboardButton(text=get_button_text("back", user_id), callback_data="back")
    ])
    
    return InlineKeyboardMarkup(inline_keyboard=keyboard_buttons)

def create_check_events_keyboard(user_id: int, channel_id: int, auto_approve: bool = False, log_requests: bool = False) -> InlineKeyboardMarkup:
    keyboard_buttons = [
        [
            InlineKeyboardButton(text=get_button_text("check", user_id), callback_data=f"check|{channel_id}")
        ],
        [
            InlineKeyboardButton(text=get_button_text("confirm_events", user_id), callback_data=f"confirm_events|{channel_id}"),
            InlineKeyboardButton(text=get_button_text("cancel_events", user_id), callback_data=f"cancel_events|{channel_id}")
        ],
        [
            InlineKeyboardButton(
                text=f"⚙️ {get_button_text('auto_approve_requests', user_id)}: {get_button_text('on' if auto_approve else 'off', user_id)}",
                callback_data=f"toggle_auto_approve|{channel_id}|{'off' if auto_approve else 'on'}"
            )
        ],
        [
            InlineKeyboardButton(
                text=f"📝 {get_button_text('log_join_requests', user_id)}: {get_button_text('on' if log_requests else 'off', user_id)}",
                callback_data=f"toggle_log_requests|{channel_id}|{'off' if log_requests else 'on'}"
            )
        ],
        [
            InlineKeyboardButton(text=get_button_text("delete_channel", user_id), callback_data=f"delete_channel|{channel_id}")
        ],
        [
            InlineKeyboardButton(text=get_button_text("back", user_id), callback_data="channels")
        ]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard_buttons)

def create_session_management_keyboard() -> InlineKeyboardMarkup:
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="➕ Akkaunt qo'shish", callback_data="add_account"),
                InlineKeyboardButton(text="👁️ Akkauntlarni ko'rish", callback_data="view_accounts")
            ],
            [
                InlineKeyboardButton(text="🗑️ Akkauntni o'chirish", callback_data="delete_account")
            ],
            [
                InlineKeyboardButton(text="💳 To'lov monitoring", callback_data="add_payment_checker")
            ],
            [
                InlineKeyboardButton(text="🔙 Orqaga", callback_data="admin_back")
            ]
        ]
    )
    return keyboard

def create_pricing_management_keyboard(user_id: int) -> InlineKeyboardMarkup:
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="➕ Narx qo'shish", callback_data="add_pricing_tier"),
                InlineKeyboardButton(text="👁️ Narxlarni ko'rish", callback_data="view_pricing_tiers")
            ],
            [
                InlineKeyboardButton(text="✏️ Narxni tahrirlash", callback_data="edit_pricing_tier"),
                InlineKeyboardButton(text="🗑️ Narxni o'chirish", callback_data="delete_pricing_tier")
            ],
            [
                InlineKeyboardButton(text="🔙 Orqaga", callback_data="admin_back")
            ]
        ]
    )
    return keyboard

def create_stars_pricing_management_keyboard(user_id: int) -> InlineKeyboardMarkup:
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="✏️ Stars narxini tahrirlash", callback_data="edit_stars_pricing"),
                InlineKeyboardButton(text="👁️ Stars narxini ko'rish", callback_data="view_stars_pricing")
            ],
            [
                InlineKeyboardButton(text="🔙 Orqaga", callback_data="admin_back")
            ]
        ]
    )
    return keyboard

def create_cabinet_keyboard(user_id: int) -> InlineKeyboardMarkup:
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text=get_button_text("topup_account", user_id), callback_data="topup_account")
            ],
            [
                InlineKeyboardButton(text=get_button_text("back_to_main", user_id), callback_data="back")
            ]
        ]
    )
    return keyboard

def create_payment_keyboard(user_id: int) -> InlineKeyboardMarkup:
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text=get_button_text("stars_payment", user_id), callback_data="payment_stars")
            ],
            [
                InlineKeyboardButton(text=get_button_text("humo_uzcard_payment", user_id), callback_data="payment_humo_uzcard")
            ],
            [
                InlineKeyboardButton(text=get_button_text("cancel_payment", user_id), callback_data="cabinet")
            ]
        ]
    )
    return keyboard
def create_stars_pricing_keyboard(user_id: int) -> InlineKeyboardMarkup:
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text=get_button_text("pricing_web", user_id), web_app={"url": "https://example.com/web/index.html"})
            ],
        ]
    )
    return keyboard
def create_language_keyboard() -> InlineKeyboardMarkup:
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🇺🇿 O'zbekcha", callback_data="lang_uz"),
                InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang_ru")
            ],
            [
                InlineKeyboardButton(text="🇺🇸 English", callback_data="lang_en")
            ]
        ]
    )
    return keyboard

def create_action_type_keyboard(user_id: int, channel_id: int, is_confirmation: bool) -> InlineKeyboardMarkup:
    action = "confirm" if is_confirmation else "cancel"
    
    keyboard = [
        [
            InlineKeyboardButton(
                text=get_button_text("by_quantity", user_id),
                callback_data=f"{action}_quantity|{channel_id}"
            )
        ],
        [
            InlineKeyboardButton(
                text=get_button_text("by_interval", user_id),
                callback_data=f"{action}_interval|{channel_id}"
            )
        ],
        [
            InlineKeyboardButton(
                text=get_button_text("cancel", user_id),
                callback_data=f"cancel|{channel_id}"
            )
        ]
    ]
    
    return InlineKeyboardMarkup(inline_keyboard=keyboard)

def create_interval_selection_keyboard(user_id: int, channel_id: int, is_confirmation: bool) -> InlineKeyboardMarkup:
    action = "confirm_action" if is_confirmation else "cancel_action"
    
    keyboard = [
        [
            InlineKeyboardButton(
                text=get_button_text("interval_1_day", user_id),
                callback_data=f"interval_1|{channel_id}|{1 if is_confirmation else 0}"
            )
        ],
        [
            InlineKeyboardButton(
                text=get_button_text("interval_7_days", user_id),
                callback_data=f"interval_7|{channel_id}|{1 if is_confirmation else 0}"
            )
        ],
        [
            InlineKeyboardButton(
                text=get_button_text("interval_30_days", user_id),
                callback_data=f"interval_30|{channel_id}|{1 if is_confirmation else 0}"
            )
        ],
        [
            InlineKeyboardButton(
                text=get_button_text("all_time", user_id),
                callback_data=f"interval_0|{channel_id}|{1 if is_confirmation else 0}"
            )
        ],
        [
            InlineKeyboardButton(
                text=get_button_text("cancel", user_id),
                callback_data=f"cancel_interval|{channel_id}"
            )
        ]
    ]
    
    return InlineKeyboardMarkup(inline_keyboard=keyboard)

def create_add_channel_keyboard(user_id: int) -> ReplyKeyboardMarkup:
    keyboard = [
        [
            KeyboardButton(
                text=get_button_text("select_channel", user_id),
                request_chat=KeyboardButtonRequestChat(
                    request_id=1,
                    chat_is_channel=True,
                    bot_is_member=True,
                    request_photo = True,
                    request_username = True,
                    request_title = True,
                    user_administrator_rights={
                        "can_manage_chat": True,
                        "can_change_info": True,
                        "can_invite_users": True,
                        "can_delete_messages": True,
                        "can_restrict_members": True,
                        "can_promote_members": True,
                        "can_manage_video_chats": False,
                        "can_pin_messages": True,
                        "can_edit_messages": True,
                        "can_post_messages": True,
                        "can_manage_topics": False,
                        "is_anonymous": False,
                        "can_post_stories": False,
                        "can_edit_stories": False,
                        "can_delete_stories": False
                    },
                    bot_administrator_rights={
                        "can_manage_chat": True,
                        "can_change_info": True,
                        "can_invite_users": True,
                        "can_delete_messages": True,
                        "can_restrict_members": True,
                        "can_promote_members": True,
                        "can_manage_video_chats": False,
                        "can_pin_messages": True,
                        "can_edit_messages": True,
                        "can_post_messages": True,
                        "can_manage_topics": False,
                        "is_anonymous": False,
                        "can_post_stories": False,
                        "can_edit_stories": False,
                        "can_delete_stories": False
                    }
                )
            )
        ],
        [
            KeyboardButton(
                text=get_button_text("select_group", user_id),
                request_chat=KeyboardButtonRequestChat(
                    request_id=2,
                    chat_is_channel=False,
                    bot_is_member=True,
                    request_photo = True,
                    request_username = True,
                    request_title = True,
                    user_administrator_rights={
                        "can_manage_chat": True,
                        "can_change_info": True,
                        "can_invite_users": True,
                        "can_delete_messages": True,
                        "can_restrict_members": True,
                        "can_promote_members": True,
                        "can_manage_video_chats": False,
                        "can_pin_messages": True,
                        "can_edit_messages": True,
                        "can_post_messages": True,
                        "can_manage_topics": False,
                        "is_anonymous": False,
                        "can_post_stories": False,
                        "can_edit_stories": False,
                        "can_delete_stories": False
                    },
                    bot_administrator_rights={
                        "can_manage_chat": True,
                        "can_change_info": True,
                        "can_invite_users": True,
                        "can_delete_messages": True,
                        "can_restrict_members": True,
                        "can_promote_members": True,
                        "can_manage_video_chats": False,
                        "can_pin_messages": True,
                        "can_edit_messages": True,
                        "can_post_messages": True,
                        "can_manage_topics": False,
                        "is_anonymous": False,
                        "can_post_stories": False,
                        "can_edit_stories": False,
                        "can_delete_stories": False
                    }
                )
            )
        ],
    
        [KeyboardButton(text=get_button_text("cancel", user_id))]
    ]
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True, one_time_keyboard=True)

def create_balance_manager_keyboard() -> InlineKeyboardMarkup:
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="➕ Pul qo'shish", callback_data="balance_add"),
                InlineKeyboardButton(text="➖ Pul ayirish", callback_data="balance_subtract")
            ],
            [
                InlineKeyboardButton(text="🔙 Orqaga", callback_data="admin_panel")
            ]
        ]
    )
    return keyboard

def create_currency_keyboard(action: str) -> InlineKeyboardMarkup:
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="💵 USD", callback_data=f"currency_usd_{action}"),
                InlineKeyboardButton(text="🇺🇿 UZS", callback_data=f"currency_uzs_{action}")
            ],
            [
                InlineKeyboardButton(text="🇷🇺 RUB", callback_data=f"currency_rub_{action}")
            ],
            [
                InlineKeyboardButton(text="🔙 Orqaga", callback_data="admin_balance_manager")
            ]
        ]
    )
    return keyboard 