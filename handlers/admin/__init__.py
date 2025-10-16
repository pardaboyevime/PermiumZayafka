from aiogram import Router
from .commands import router as commands_router
from .statistics import router as statistics_router
from .callbacks import router as callbacks_router
from .messages import router as messages_router
from .sessions import router as sessions_router
from .pricing import router as pricing_router
from .stars_pricing import router as stars_pricing_router
from .balance_manager import router as balance_manager_router
from .payment_checker import router as payment_checker_router
from .states import AdminState

admin_router = Router()
admin_router.include_router(commands_router)
admin_router.include_router(statistics_router)
admin_router.include_router(callbacks_router)
admin_router.include_router(sessions_router) 
admin_router.include_router(messages_router)
admin_router.include_router(pricing_router)
admin_router.include_router(stars_pricing_router)
admin_router.include_router(balance_manager_router)
admin_router.include_router(payment_checker_router)