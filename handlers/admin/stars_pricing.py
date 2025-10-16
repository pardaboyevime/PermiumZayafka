from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database.database import get_database
from database.models import StarsPrice
from functions.keyboards import create_stars_pricing_management_keyboard
from locales.translations import get_text as _get_text

router = Router()
db = get_database()

class StarsPricingStates(StatesGroup):
    waiting_for_price_usd = State()
    waiting_for_price_uzs = State()
    waiting_for_price_rub = State()

@router.callback_query(F.data == "admin_stars_pricing")
async def admin_stars_pricing_menu(callback: CallbackQuery):
    user_id = callback.from_user.id
    await callback.answer()
    
    await callback.message.edit_text(
        _get_text("admin_stars_pricing_menu", user_id),
        parse_mode="HTML",
        reply_markup=create_stars_pricing_management_keyboard(user_id)
    )

@router.callback_query(F.data == "view_stars_pricing")
async def view_stars_pricing(callback: CallbackQuery):
    user_id = callback.from_user.id
    await callback.answer()
    
    try:
        session = db.SessionLocal()
        stars_price = session.query(StarsPrice).filter(StarsPrice.is_active == True).first()
        
        if not stars_price:
            await callback.message.edit_text(
                _get_text("no_stars_pricing", user_id),
                parse_mode="HTML",
                reply_markup=create_stars_pricing_management_keyboard(user_id)
            )
            return
        
        text = _get_text("stars_pricing_info", user_id) + "\n\n"
        text += f"💵 USD: ${stars_price.price_per_star_usd:.3f}/star\n"
        text += f"💰 UZS: {stars_price.price_per_star_uzs:.0f} so'm/star\n"
        text += f"₽ RUB: {stars_price.price_per_star_rub:.2f}/star\n"
        
        await callback.message.edit_text(
            text,
            parse_mode="HTML",
            reply_markup=create_stars_pricing_management_keyboard(user_id)
        )
        
    except Exception as e:
        await callback.message.edit_text(
            _get_text("error_viewing_stars_pricing", user_id, error=str(e)),
            parse_mode="HTML",
            reply_markup=create_stars_pricing_management_keyboard(user_id)
        )
    finally:
        session.close()

@router.callback_query(F.data == "edit_stars_pricing")
async def edit_stars_pricing_start(callback: CallbackQuery, state: FSMContext):
    user_id = callback.from_user.id
    await callback.answer()
    
    await callback.message.edit_text(
        _get_text("enter_stars_price_usd", user_id),
        reply_markup=create_inline_keyboard([(_get_text("cancel", user_id), "admin_stars_pricing")]),
        parse_mode="HTML"
    )
    await state.set_state(StarsPricingStates.waiting_for_price_usd)

@router.message(StarsPricingStates.waiting_for_price_usd)
async def handle_stars_price_usd(message: Message, state: FSMContext):
    user_id = message.from_user.id
    
    try:
        price_usd = float(message.text.strip())
        await state.update_data(price_usd=price_usd)
        
        await message.answer(_get_text("enter_stars_price_uzs", user_id))
        await state.set_state(StarsPricingStates.waiting_for_price_uzs)
        
    except ValueError:
        await message.answer(_get_text("invalid_number", user_id))

@router.message(StarsPricingStates.waiting_for_price_uzs)
async def handle_stars_price_uzs(message: Message, state: FSMContext):
    user_id = message.from_user.id
    
    try:
        price_uzs = float(message.text.strip())
        await state.update_data(price_uzs=price_uzs)
        
        await message.answer(_get_text("enter_stars_price_rub", user_id))
        await state.set_state(StarsPricingStates.waiting_for_price_rub)
        
    except ValueError:
        await message.answer(_get_text("invalid_number", user_id))

@router.message(StarsPricingStates.waiting_for_price_rub)
async def handle_stars_price_rub(message: Message, state: FSMContext):
    user_id = message.from_user.id
    
    try:
        price_rub = float(message.text.strip())
        data = await state.get_data()
        
        session = db.SessionLocal()
        
        existing_prices = session.query(StarsPrice).filter(StarsPrice.is_active == True).all()
        for price in existing_prices:
            price.is_active = False
        
        stars_price = StarsPrice(
            price_per_star_usd=data['price_usd'],
            price_per_star_uzs=data['price_uzs'],
            price_per_star_rub=price_rub,
            is_active=True
        )
        
        session.add(stars_price)
        session.commit()
        
        await message.answer(
            _get_text("stars_pricing_updated", user_id),
            reply_markup=create_stars_pricing_management_keyboard(user_id),
            parse_mode="HTML"
        )
        
    except Exception as e:
        await message.answer(_get_text("error_updating_stars_pricing", user_id, error=str(e)))
    finally:
        session.close()
        await state.clear()

def create_inline_keyboard(buttons):
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    keyboard = []
    for text, callback_data in buttons:
        keyboard.append([InlineKeyboardButton(text=text, callback_data=callback_data)])
    return InlineKeyboardMarkup(inline_keyboard=keyboard) 