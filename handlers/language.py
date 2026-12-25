from aiogram import Router, F
from aiogram.types import Message
from database import get_language, set_language
from keyboards.main_menu import language_keyboard, main_menu
from utils.translations import tr

router = Router()

@router.message(F.text.in_({"🌍 Tilni o‘zgartirish","🌍 Изменить язык","🌍 Change language"}))
async def language(message: Message):
    lang = await get_language(message.from_user.id)
    await message.answer(tr(lang,"choose_lang"), reply_markup=language_keyboard())
