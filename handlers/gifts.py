from aiogram import Router, F
from aiogram.types import Message
from database import get_language
from utils.helpers import load_json
from utils.translations import tr
import random

router = Router()
CATS = {"father":"father","mother":"mother","friend":"friend","brother":"brother","sister":"sister","teacher":"teacher"}

@router.message(F.text.in_({"🎁 Sovg‘a g‘oyalari","🎁 Идеи подарков","🎁 Gift ideas"}))
async def gifts(message: Message):
    lang = await get_language(message.from_user.id)
    names = {"uz":["Ota","Ona","Do‘st","Aka/uka","Opa/singil","Ustoz"],
             "ru":["Папа","Мама","Друг","Брат","Сестра","Учитель"],
             "en":["Father","Mother","Friend","Brother","Sister","Teacher"]}[lang]
    await message.answer(tr(lang,"gift_for")+"\n\n"+ "\n".join(f"/gift_{k} — {n}" for k,n in zip(CATS,names)))

@router.message(F.text.startswith("/gift_"))
async def gift_category(message: Message):
    lang = await get_language(message.from_user.id)
    key = message.text.replace("/gift_","",1)
    data = load_json("gifts.json")
    rows = data.get(key, {}).get(lang, [])
    await message.answer("🎁 "+(random.choice(rows) if rows else tr(lang,"not_found")))
