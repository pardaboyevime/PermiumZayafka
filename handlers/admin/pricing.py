from aiogram import Router, F
from aiogram.types import CallbackQuery, Message, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database.database import get_database
from database.models import PricingTier
from functions.keyboards import create_pricing_management_keyboard
from locales.translations import get_text as _get_text

router = Router()
db = get_database()

class PricingStates(StatesGroup):
    waiting_for_price_usd = State()
    waiting_for_price_uzs = State()
    waiting_for_price_rub = State()
    waiting_for_description = State()
    waiting_for_edit_price_usd = State()
    waiting_for_edit_price_uzs = State()
    waiting_for_edit_price_rub = State()
    waiting_for_edit_description = State()

def create_inline_keyboard(buttons):
    keyboard = []
    for text, callback_data in buttons:
        keyboard.append([InlineKeyboardButton(text=text, callback_data=callback_data)])
    return InlineKeyboardMarkup(inline_keyboard=keyboard)

@router.callback_query(F.data == "admin_pricing")
async def admin_pricing_menu(callback: CallbackQuery):
    user_id = callback.from_user.id
    await callback.answer()
    
    await callback.message.edit_text(
        _get_text("admin_pricing_menu", user_id),
        reply_markup=create_pricing_management_keyboard(user_id),
        parse_mode="HTML"
    )

@router.callback_query(F.data == "add_pricing_tier")
async def add_pricing_tier_start(callback: CallbackQuery, state: FSMContext):
    user_id = callback.from_user.id
    await callback.answer()
    
    session = db.SessionLocal()
    try:
        existing_tier = session.query(PricingTier).filter(PricingTier.is_active == True).first()
        if existing_tier:
            await callback.message.edit_text(
                _get_text("pricing_already_exists", user_id),
                reply_markup=create_pricing_management_keyboard(user_id),
                parse_mode="HTML"
            )
            return
    finally:
        session.close()
    
    await callback.message.edit_text(
        _get_text("enter_price_usd_1000", user_id),
        reply_markup=create_inline_keyboard([(_get_text("cancel", user_id), "admin_pricing")]),
        parse_mode="HTML"
    )
    await state.set_state(PricingStates.waiting_for_price_usd)

@router.message(PricingStates.waiting_for_price_usd)
async def handle_price_usd(message: Message, state: FSMContext):
    user_id = message.from_user.id
    print(f"price_usd: {message.text}")
    try:
        price_usd_1000 = float(message.text.strip())
        price_per_request_usd = price_usd_1000 / 1000
        await state.update_data(price_per_request_usd=price_per_request_usd, price_usd_1000=price_usd_1000)
        
        await message.answer(_get_text("enter_price_uzs_1000", user_id))
        await state.set_state(PricingStates.waiting_for_price_uzs)
        
    except ValueError:
        await message.answer(_get_text("invalid_number", user_id))
    except Exception as e:
        print(f"Error in handle_price_usd: {e}")
        await message.answer(_get_text("invalid_number", user_id))

@router.message(PricingStates.waiting_for_price_uzs)
async def handle_price_uzs(message: Message, state: FSMContext):
    user_id = message.from_user.id
    print(f"price_uzs: {message.text}")
    try:
        price_uzs_1000 = float(message.text.strip())
        price_per_request_uzs = price_uzs_1000 / 1000
        await state.update_data(price_per_request_uzs=price_per_request_uzs, price_uzs_1000=price_uzs_1000)
        
        await message.answer(_get_text("enter_price_rub_1000", user_id))
        await state.set_state(PricingStates.waiting_for_price_rub)
        
    except ValueError:
        await message.answer(_get_text("invalid_number", user_id))
    except Exception as e:
        print(f"Error in handle_price_uzs: {e}")
        await message.answer(_get_text("invalid_number", user_id))

@router.message(PricingStates.waiting_for_price_rub)
async def handle_price_rub(message: Message, state: FSMContext):
    user_id = message.from_user.id
    print(f"price_rub: {message.text}")
    try:
        price_rub_1000 = float(message.text.strip())
        price_per_request_rub = price_rub_1000 / 1000
        await state.update_data(price_per_request_rub=price_per_request_rub, price_rub_1000=price_rub_1000)
        
        await message.answer(_get_text("enter_description", user_id))
        await state.set_state(PricingStates.waiting_for_description)
        
    except ValueError:
        await message.answer(_get_text("invalid_number", user_id))
    except Exception as e:
        print(f"Error in handle_price_rub: {e}")
        await message.answer(_get_text("invalid_number", user_id))

@router.message(PricingStates.waiting_for_description)
async def handle_description(message: Message, state: FSMContext):
    user_id = message.from_user.id
    
    try:
        data = await state.get_data()
        description = message.text.strip()
        
        session = db.SessionLocal()
        
        existing_tiers = session.query(PricingTier).filter(PricingTier.is_active == True).all()
        for tier in existing_tiers:
            tier.is_active = False
        
        pricing_tier = PricingTier(
            price_per_request_usd=data['price_per_request_usd'],
            price_per_request_uzs=data['price_per_request_uzs'],
            price_per_request_rub=data['price_per_request_rub'],
            description=description,
            is_active=True
        )
        
        session.add(pricing_tier)
        session.commit()
        
        summary_text = f"✅ Narx muvaffaqiyatli qo'shildi!\n\n"
        summary_text += f"📊 1000 ta so'rov uchun:\n"
        summary_text += f"   💵 USD: ${data['price_usd_1000']:.2f}\n"
        summary_text += f"   💰 UZS: {data['price_uzs_1000']:.0f} so'm\n"
        summary_text += f"   ₽ RUB: {data['price_rub_1000']:.2f}\n\n"
        summary_text += f"📊 Bitta so'rov uchun:\n"
        summary_text += f"   💵 USD: ${data['price_per_request_usd']:.4f}/dona\n"
        summary_text += f"   💰 UZS: {data['price_per_request_uzs']:.2f} so'm/dona\n"
        summary_text += f"   ₽ RUB: {data['price_per_request_rub']:.4f}/dona"
        
        await message.answer(
            summary_text,
            reply_markup=create_pricing_management_keyboard(user_id),
            parse_mode="HTML"
        )
        
    except Exception as e:
        print(f"Error in handle_description: {e}")
        await message.answer(_get_text("error_adding_pricing", user_id, error=str(e)))
    finally:
        session.close()
        await state.clear()

@router.callback_query(F.data == "edit_pricing_tier")
async def edit_pricing_tier_start(callback: CallbackQuery, state: FSMContext):
    user_id = callback.from_user.id
    await callback.answer()
    
    try:
        session = db.SessionLocal()
        existing_tier = session.query(PricingTier).filter(PricingTier.is_active == True).first()
        
        if not existing_tier:
            await callback.message.edit_text(
                _get_text("no_pricing_tiers", user_id),
                reply_markup=create_pricing_management_keyboard(user_id),
                parse_mode="HTML"
            )
            return
        
        price_usd_1000 = existing_tier.price_per_request_usd * 1000
        price_uzs_1000 = existing_tier.price_per_request_uzs * 1000
        price_rub_1000 = existing_tier.price_per_request_rub * 1000
        
        current_text = f"📊 Hozirgi narx:\n\n"
        current_text += f"1000 ta so'rov uchun:\n"
        current_text += f"   💵 USD: ${price_usd_1000:.2f}\n"
        current_text += f"   💰 UZS: {price_uzs_1000:.0f} so'm\n"
        current_text += f"   ₽ RUB: {price_rub_1000:.2f}\n\n"
        current_text += f"Yangi USD narxini kiriting (1000 ta so'rov uchun):"
        
        await state.update_data(tier_id=existing_tier.id)
        await callback.message.edit_text(
            current_text,
            reply_markup=create_inline_keyboard([(_get_text("cancel", user_id), "admin_pricing")]),
            parse_mode="HTML"
        )
        await state.set_state(PricingStates.waiting_for_edit_price_usd)
        
    except Exception as e:
        print(f"Error in edit_pricing_tier_start: {e}")
        await callback.message.edit_text(
            _get_text("error_editing_pricing", user_id, error=str(e)),
            reply_markup=create_pricing_management_keyboard(user_id),
            parse_mode="HTML"
        )
    finally:
        session.close()

@router.message(PricingStates.waiting_for_edit_price_usd)
async def handle_edit_price_usd(message: Message, state: FSMContext):
    user_id = message.from_user.id
    
    try:
        price_usd_1000 = float(message.text.strip())
        price_per_request_usd = price_usd_1000 / 1000
        await state.update_data(price_per_request_usd=price_per_request_usd, price_usd_1000=price_usd_1000)
        
        await message.answer(_get_text("enter_price_uzs_1000", user_id))
        await state.set_state(PricingStates.waiting_for_edit_price_uzs)
        
    except ValueError:
        await message.answer(_get_text("invalid_number", user_id))
    except Exception as e:
        print(f"Error in handle_edit_price_usd: {e}")
        await message.answer(_get_text("invalid_number", user_id))

@router.message(PricingStates.waiting_for_edit_price_uzs)
async def handle_edit_price_uzs(message: Message, state: FSMContext):
    user_id = message.from_user.id
    
    try:
        price_uzs_1000 = float(message.text.strip())
        price_per_request_uzs = price_uzs_1000 / 1000
        await state.update_data(price_per_request_uzs=price_per_request_uzs, price_uzs_1000=price_uzs_1000)
        
        await message.answer(_get_text("enter_price_rub_1000", user_id))
        await state.set_state(PricingStates.waiting_for_edit_price_rub)
        
    except ValueError:
        await message.answer(_get_text("invalid_number", user_id))
    except Exception as e:
        print(f"Error in handle_edit_price_uzs: {e}")
        await message.answer(_get_text("invalid_number", user_id))

@router.message(PricingStates.waiting_for_edit_price_rub)
async def handle_edit_price_rub(message: Message, state: FSMContext):
    user_id = message.from_user.id
    
    try:
        price_rub_1000 = float(message.text.strip())
        price_per_request_rub = price_rub_1000 / 1000
        await state.update_data(price_per_request_rub=price_per_request_rub, price_rub_1000=price_rub_1000)
        
        await message.answer(_get_text("enter_description", user_id))
        await state.set_state(PricingStates.waiting_for_edit_description)
        
    except ValueError:
        await message.answer(_get_text("invalid_number", user_id))
    except Exception as e:
        print(f"Error in handle_edit_price_rub: {e}")
        await message.answer(_get_text("invalid_number", user_id))

@router.message(PricingStates.waiting_for_edit_description)
async def handle_edit_description(message: Message, state: FSMContext):
    user_id = message.from_user.id
    
    try:
        data = await state.get_data()
        description = message.text.strip()
        
        session = db.SessionLocal()
        
        tier = session.query(PricingTier).filter(PricingTier.id == data['tier_id']).first()
        if not tier:
            await message.answer(_get_text("pricing_tier_not_found", user_id))
            return
        
        tier.price_per_request_usd = data['price_per_request_usd']
        tier.price_per_request_uzs = data['price_per_request_uzs']
        tier.price_per_request_rub = data['price_per_request_rub']
        tier.description = description
        
        session.commit()
        
        summary_text = f"✅ Narx muvaffaqiyatli yangilandi!\n\n"
        summary_text += f"📊 1000 ta so'rov uchun:\n"
        summary_text += f"   💵 USD: ${data['price_usd_1000']:.2f}\n"
        summary_text += f"   💰 UZS: {data['price_uzs_1000']:.0f} so'm\n"
        summary_text += f"   ₽ RUB: {data['price_rub_1000']:.2f}\n\n"
        summary_text += f"📊 Bitta so'rov uchun:\n"
        summary_text += f"   💵 USD: ${data['price_per_request_usd']:.4f}/dona\n"
        summary_text += f"   💰 UZS: {data['price_per_request_uzs']:.2f} so'm/dona\n"
        summary_text += f"   ₽ RUB: {data['price_per_request_rub']:.4f}/dona"
        
        await message.answer(
            summary_text,
            reply_markup=create_pricing_management_keyboard(user_id),
            parse_mode="HTML"
        )
        
    except Exception as e:
        print(f"Error in handle_edit_description: {e}")
        await message.answer(_get_text("error_updating_pricing", user_id, error=str(e)))
    finally:
        session.close()
        await state.clear()

@router.callback_query(F.data == "delete_pricing_tier")
async def delete_pricing_tier(callback: CallbackQuery):
    user_id = callback.from_user.id
    await callback.answer()
    
    try:
        session = db.SessionLocal()
        existing_tier = session.query(PricingTier).filter(PricingTier.is_active == True).first()
        
        if not existing_tier:
            await callback.message.edit_text(
                _get_text("no_pricing_tiers", user_id),
                reply_markup=create_pricing_management_keyboard(user_id),
                parse_mode="HTML"
            )
            return
        
        existing_tier.is_active = False
        session.commit()
        
        await callback.message.edit_text(
            _get_text("pricing_tier_deleted", user_id),
            reply_markup=create_pricing_management_keyboard(user_id),
            parse_mode="HTML"
        )
        
    except Exception as e:
        print(f"Error in delete_pricing_tier: {e}")
        await callback.message.edit_text(
            _get_text("error_deleting_pricing", user_id, error=str(e)),
            reply_markup=create_pricing_management_keyboard(user_id),
            parse_mode="HTML"
        )
    finally:
        session.close()

@router.callback_query(F.data == "view_pricing_tiers")
async def view_pricing_tiers(callback: CallbackQuery):
    user_id = callback.from_user.id
    await callback.answer()
    
    try:
        session = db.SessionLocal()
        pricing_tiers = session.query(PricingTier).filter(PricingTier.is_active == True).all()
        
        if not pricing_tiers:
            await callback.message.edit_text(
                _get_text("no_pricing_tiers", user_id),
                reply_markup=create_pricing_management_keyboard(user_id),
                parse_mode="HTML"
            )
            return
        
        text = _get_text("pricing_tiers_list", user_id) + "\n\n"
        for tier in pricing_tiers:
            price_usd_1000 = tier.price_per_request_usd * 1000
            price_uzs_1000 = tier.price_per_request_uzs * 1000
            price_rub_1000 = tier.price_per_request_rub * 1000
            
            text += f"📊 1000 ta so'rov uchun:\n"
            text += f"   💵 USD: ${price_usd_1000:.2f}\n"
            text += f"   💰 UZS: {price_uzs_1000:.0f} so'm\n"
            text += f"   ₽ RUB: {price_rub_1000:.2f}\n\n"
            text += f"📊 Bitta so'rov uchun:\n"
            text += f"   💵 USD: ${tier.price_per_request_usd:.4f}/dona\n"
            text += f"   💰 UZS: {tier.price_per_request_uzs:.2f} so'm/dona\n"
            text += f"   ₽ RUB: {tier.price_per_request_rub:.4f}/dona\n"
            if tier.description:
                text += f"   📝 {tier.description}\n"
            text += "\n"
        
        await callback.message.edit_text(
            text,
            reply_markup=create_pricing_management_keyboard(user_id),
            parse_mode="HTML"
        )
        
    except Exception as e:
        print(f"Error in view_pricing_tiers: {e}")
        await callback.message.edit_text(
            _get_text("error_viewing_pricing", user_id, error=str(e)),
            reply_markup=create_pricing_management_keyboard(user_id),
            parse_mode="HTML"
        )
    finally:
        session.close() 