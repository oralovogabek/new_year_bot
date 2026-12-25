from aiogram import Router, F
from aiogram.types import Message
from database import get_language
from utils.helpers import load_json
from utils.translations import tr
import random

router = Router()

@router.message(F.text.in_({"🌟 Random tilaklar","🌟 Случайное пожелание","🌟 Random wishes"}))
async def wish(message: Message):
    lang = await get_language(message.from_user.id)
    value = random.choice(load_json("wishes.json")[lang])
    await message.answer(tr(lang,"wish",value=value))
