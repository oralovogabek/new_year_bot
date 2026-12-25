from aiogram import Router, F
from aiogram.types import Message
from database import get_language
from utils.helpers import load_json
from utils.translations import tr
import random

router = Router()
CATS = {"parents":"👨‍👩‍👧 Ota-onam uchun","friend":"🧑‍🤝‍🧑 Do‘stim uchun","teacher":"👩‍🏫 Ustozim uchun",
        "family":"🏡 Oila uchun","colleague":"💼 Hamkasb uchun","formal":"🎩 Rasmiy","short":"✨ Qisqa"}

@router.message(F.text.in_({"🎅 Yangi yil tabriklari","🎅 Поздравления","🎅 Greetings"}))
async def greetings(message: Message):
    lang = await get_language(message.from_user.id)
    buttons = "\n".join(f"/greet_{k} — {v}" for k,v in CATS.items())
    await message.answer(tr(lang,"categories")+"\n\n"+buttons+"\n\nMasalan: /greet_friend")

@router.message(F.text.startswith("/greet_"))
async def greeting_category(message: Message):
    lang = await get_language(message.from_user.id)
    key = message.text.replace("/greet_","",1)
    data = load_json("greetings.json")
    rows = data.get(key, {}).get(lang, [])
    if not rows:
        await message.answer(tr(lang,"not_found")); return
    await message.answer("🎅 "+random.choice(rows))
