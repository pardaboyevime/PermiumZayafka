from aiogram import Router, F
from aiogram.types import Message
from aiogram.fsm.context import FSMContext

router = Router()

@router.message(F.text)
async def echo_message(message: Message):
    await message.answer(f"📝 Siz yozgan xabar: {message.text}")

@router.message(F.photo)
async def handle_photo(message: Message):
    await message.answer("📸 Rasm qabul qilindi!")

@router.message(F.video)
async def handle_video(message: Message):
    await message.answer("🎥 Video qabul qilindi!")

@router.message(F.document)
async def handle_document(message: Message):
    await message.answer("📄 Hujjat qabul qilindi!")

@router.message(F.voice)
async def handle_voice(message: Message):
    await message.answer("🎤 Ovozli xabar qabul qilindi!")

@router.message(F.sticker)
async def handle_sticker(message: Message):
    await message.answer("😀 Sticker qabul qilindi!") 