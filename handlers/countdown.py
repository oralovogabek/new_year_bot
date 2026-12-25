from aiogram import Router, F
from aiogram.types import Message
from database import get_language
from utils.countdown import remaining
from utils.translations import tr

router = Router()

@router.message(F.text.in_({"⏳ Countdown","⏳ Обратный отсчёт","⏳ Countdown"}))
async def countdown(message: Message):
    lang = await get_language(message.from_user.id)
    d,h,m,s = remaining()
    await message.answer(tr(lang,"countdown_text",days=d,hours=h,minutes=m,seconds=s))
