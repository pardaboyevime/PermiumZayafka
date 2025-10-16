from aiogram import Router
from .commands import router as commands_router
from .channels import router as channels_router
from .cabinet import router as cabinet_router
from .info import router as info_router
from .language import router as language_router
from .navigation import router as navigation_router

user_router = Router()
user_router.include_router(commands_router)
user_router.include_router(channels_router)
user_router.include_router(cabinet_router)
user_router.include_router(info_router)
user_router.include_router(language_router)
user_router.include_router(navigation_router)
from .join_requests import router as join_requests_router
user_router.include_router(join_requests_router) 