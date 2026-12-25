from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.types import Message
from database import upsert_user, get_language
from keyboards.main_menu import main_menu, language_keyboard
from utils.translations import tr

router = Router()

@router.message(CommandStart())
async def start(message: Message):
    await upsert_user(message.from_user)
    await message.answer(tr("uz","choose_lang"), reply_markup=language_keyboard())

@router.message(F.text.in_({"🇺🇿 O‘zbekcha","🇷🇺 Русский","🇬🇧 English"}))
async def choose_language(message: Message):
    mapping = {"🇺🇿 O‘zbekcha":"uz","🇷🇺 Русский":"ru","🇬🇧 English":"en"}
    lang = mapping[message.text]
    await upsert_user(message.from_user, lang)
    await message.answer(tr(lang,"welcome"), reply_markup=main_menu(lang))
