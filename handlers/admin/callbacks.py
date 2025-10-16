from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from locales.translations import get_text
from functions.keyboards import create_admin_keyboard, create_main_keyboard, create_session_management_keyboard, create_balance_manager_keyboard, create_currency_keyboard
from config import ADMIN_ID, DEVELOPER_USERNAME
from .states import AdminState
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

router = Router()


@router.callback_query(F.data == "admin_users")
async def callback_admin_users(callback: CallbackQuery):
    if callback.from_user.id != ADMIN_ID:
        return
    
    user_id = callback.from_user.id
    await callback.answer("Foydalanuvchilar sahifasi ochildi!")
    
    from database.database import get_database
    db = get_database()
    
    users = db.get_all_users()
    users_text = f"👥 <b>Foydalanuvchilar ro'yxati:</b>\n\n"
    
    for user in users[:10]:
        balances = db.get_user_all_balances(user.user_id)
        users_text += f"• {user.first_name} (@{user.username or 'N/A'}) - ${balances['USD']:.3f} | {balances['UZS']} so'm | ₽{balances['RUB']:.2f}\n"
    
    if len(users) > 10:
        users_text += f"\n... va {len(users) - 10} ta boshqa"
    
    await callback.message.edit_text(
        users_text,
        parse_mode="HTML",
        reply_markup=create_admin_keyboard(user_id)
    )

@router.callback_query(F.data == "admin_panel")
async def callback_admin_panel(callback: CallbackQuery):
    if callback.from_user.id != ADMIN_ID:
        return
    
    user_id = callback.from_user.id
    await callback.answer("Admin panelga qaytildi!")
    
    admin_text = get_text("admin_panel", user_id)
    
    await callback.message.edit_text(
        admin_text,
        parse_mode="HTML",
        reply_markup=create_admin_keyboard(user_id)
    )

@router.callback_query(F.data == "admin_back")
async def callback_admin_back(callback: CallbackQuery):
    if callback.from_user.id != ADMIN_ID:
        return
    
    user_id = callback.from_user.id
    await callback.answer("Admin panelga qaytildi!")
    
    admin_text = get_text("admin_panel", user_id)
    
    await callback.message.edit_text(
        admin_text,
        parse_mode="HTML",
        reply_markup=create_admin_keyboard(user_id)
    )

@router.callback_query(F.data == "admin_broadcast")
async def callback_admin_broadcast(callback: CallbackQuery, state: FSMContext):
    if callback.from_user.id != ADMIN_ID:
        return
    
    user_id = callback.from_user.id
    await callback.answer("Broadcast sahifasi ochildi!")
    
    await state.set_state(AdminState.waiting_for_broadcast_message)
    
    broadcast_text = "📢 <b>Broadcast xabar yuborish:</b>\n\nYubormoqchi bo'lgan xabaringizni yozing:"
    
    await callback.message.edit_text(
        broadcast_text,
        parse_mode="HTML",
        reply_markup=create_admin_keyboard(user_id)
    )

@router.callback_query(F.data == "admin_settings")
async def callback_admin_settings(callback: CallbackQuery):
    if callback.from_user.id != ADMIN_ID:
        return
    
    user_id = callback.from_user.id
    await callback.answer("Sozlamalar sahifasi ochildi!")
    
    from database.database import get_database
    db = get_database()
    
    current_stars_price = db.get_stars_price()
    if current_stars_price:
        price_text = f"💵 USD: ${current_stars_price.price_per_star_usd:.3f}\n   💰 UZS: {current_stars_price.price_per_star_uzs} so'm\n   ₽ RUB: {current_stars_price.price_per_star_rub:.2f}"
    else:
        price_text = "Belgilanmagan"
    
    settings_text = f"""
⚙️ <b>Bot sozlamalari:</b>

⭐️ Hozirgi STARS narxi:
{price_text}

📱 Pyrogram sessionlari boshqaruvi
💰 STARS narxi belgilash
    """
    
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="📱 Sessionlar", callback_data="admin_sessions"),
                InlineKeyboardButton(text="⭐️ STARS narxi", callback_data="admin_stars_price")
            ],
            [
                InlineKeyboardButton(text="🔙 Orqaga", callback_data="admin_back")
            ]
        ]
    )
    
    await callback.message.edit_text(
        settings_text,
        parse_mode="HTML",
        reply_markup=keyboard
    )

@router.callback_query(F.data == "admin_stars_price")
async def callback_admin_stars_price(callback: CallbackQuery, state: FSMContext):
    if callback.from_user.id != ADMIN_ID:
        return
    
    user_id = callback.from_user.id
    await callback.answer("STARS narxi sahifasi ochildi!")
    
    from database.database import get_database
    db = get_database()
    
    current_stars_price = db.get_stars_price()
    price_history = db.get_stars_price_history()
    
    price_text = f"{current_stars_price.price_per_star} so'm" if current_stars_price else "Belgilanmagan"
    
    stars_price_text = f"""
⭐️ <b>STARS narxi boshqaruvi:</b>

💰 Hozirgi narx: {price_text}

📊 Narx tarixi:
"""
    
    for i, price in enumerate(price_history[:5], 1):
        status = "✅ Faol" if price.is_active else "❌ Faol emas"
        stars_price_text += f"{i}. {price.price_per_star} so'm - {status}\n"
    
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="💰 Yangi narx", callback_data="admin_set_stars_price")
            ],
            [
                InlineKeyboardButton(text="🔙 Orqaga", callback_data="admin_settings")
            ]
        ]
    )
    
    await callback.message.edit_text(
        stars_price_text,
        parse_mode="HTML",
        reply_markup=keyboard
    )

@router.callback_query(F.data == "admin_set_stars_price")
async def callback_admin_set_stars_price(callback: CallbackQuery, state: FSMContext):
    if callback.from_user.id != ADMIN_ID:
        return
    
    user_id = callback.from_user.id
    await callback.answer("Yangi narx kiritish sahifasi ochildi!")
    
    await state.set_state(AdminState.waiting_for_stars_price)
    
    set_price_text = "💰 <b>Yangi STARS narxini kiriting:</b>\n\nMasalan: 1.5 (1.5 so'm)"
    
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🔙 Bekor qilish", callback_data="admin_stars_price")
            ]
        ]
    )
    
    await callback.message.edit_text(
        set_price_text,
        parse_mode="HTML",
        reply_markup=keyboard
    )

@router.callback_query(F.data == "admin_sessions")
async def callback_admin_sessions(callback: CallbackQuery):
    if callback.from_user.id != ADMIN_ID:
        return
    
    user_id = callback.from_user.id
    await callback.answer("Sessionlar sahifasi ochildi!")
    
    await callback.message.edit_text(
        "📱 <b>Pyrogram sessionlari:</b>",
        parse_mode="HTML",
        reply_markup=create_session_management_keyboard()
    )



@router.callback_query(F.data == "admin_back" or F.data == "back_to_admin_panel" or F.data == "admin_panel")
async def callback_admin_back(callback: CallbackQuery):
    if callback.from_user.id != ADMIN_ID:
        return
    
    user_id = callback.from_user.id
    await callback.answer("Admin panelga qaytildi!")
    
    await callback.message.edit_text(
        "🔧 <b>Admin panel:</b>\n\nMavjud funksiyalar:\n📊 Statistika\n👥 Foydalanuvchilar\n📢 Broadcast\n⚙️ Sozlamalar",
        parse_mode="HTML",
        reply_markup=create_admin_keyboard(user_id)
    )

@router.message(AdminState.waiting_for_broadcast_message)
async def handle_admin_broadcast(message: Message, state: FSMContext):
    current_state = await state.get_state()
    
    if current_state == AdminState.waiting_for_broadcast_message:
        await state.clear()
        
        from database.database import get_database
        db = get_database()
        
        users = db.get_all_users()
        sent_count = 0
        
        for user in users:
            try:
                await message.bot.send_message(
                    chat_id=user.user_id,
                    text=message.text,
                    parse_mode="HTML"
                )
                sent_count += 1
            except Exception:
                continue
        
        await message.answer(
            f"✅ Broadcast xabar yuborildi!\n\n📊 Yuborilgan: {sent_count}/{len(users)} foydalanuvchiga",
            parse_mode="HTML"
        )

