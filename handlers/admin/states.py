from aiogram.fsm.state import State, StatesGroup

class AdminState(StatesGroup):
    waiting_for_broadcast_message = State()
    waiting_for_stars_price = State()
    
    waiting_for_phone = State()
    waiting_for_phone_code = State()
    waiting_for_2fa_password = State()
    waiting_for_delete_account = State() 