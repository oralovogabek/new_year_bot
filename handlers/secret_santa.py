from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message
from database import (get_language, add_santa_group, join_santa, get_santa_group,
                      get_santa_members, save_santa_draw)
from utils.translations import tr
import random

router = Router()
WAITING = set()

@router.message(Command("secret_santa"))
async def santa_help(message: Message):
    lang = await get_language(message.from_user.id)
    await message.answer(tr(lang,"santa_menu"))

@router.message(Command("create_santa"))
async def create_start(message: Message):
    lang = await get_language(message.from_user.id)
    WAITING.add(message.from_user.id)
    await message.answer(tr(lang,"santa_name"))

@router.message(lambda m: m.from_user and m.from_user.id in WAITING)
async def create_group(message: Message):
    WAITING.discard(message.from_user.id)
    name = (message.text or "").strip()[:60]
    if not name:
        await message.answer("Guruh nomi bo‘sh bo‘lmasin."); return
    group_id = await add_santa_group(name,message.from_user.id)
    await join_santa(group_id,message.from_user.id)
    lang = await get_language(message.from_user.id)
    await message.answer(tr(lang,"santa_created",id=group_id))

@router.message(Command("join_santa"))
async def join_group(message: Message):
    lang = await get_language(message.from_user.id)
    try: group_id = int(message.text.split(maxsplit=1)[1])
    except (IndexError,ValueError):
        await message.answer("Format: /join_santa ID"); return
    group = await get_santa_group(group_id)
    if not group or group[3] != "open":
        await message.answer(tr(lang,"not_found")); return
    if await join_santa(group_id,message.from_user.id):
        await message.answer(tr(lang,"santa_joined"))
    else:
        await message.answer("Siz bu guruhga avval qo‘shilgansiz.")

@router.message(Command("draw_santa"))
async def draw(message: Message):
    lang = await get_language(message.from_user.id)
    try: group_id = int(message.text.split(maxsplit=1)[1])
    except (IndexError,ValueError):
        await message.answer("Format: /draw_santa ID"); return
    group = await get_santa_group(group_id)
    if not group or group[2] != message.from_user.id or group[3] != "open":
        await message.answer("Faqat guruh tashkilotchisi qur’a tashlay oladi."); return
    members = await get_santa_members(group_id)
    if len(members) < 3:
        await message.answer("Kamida 3 ishtirokchi kerak."); return
    receivers = members[:]
    for _ in range(100):
        random.shuffle(receivers)
        if all(a != b for a,b in zip(members,receivers)): break
    else:
        await message.answer("Qur’a tuzilmadi, qayta urinib ko‘ring."); return
    await save_santa_draw(group_id,list(zip(members,receivers)))
    ok, bad = 0, []
    for giver, receiver in zip(members,receivers):
        try:
            person = await message.bot.get_chat(receiver)
            await message.bot.send_message(giver, tr(await get_language(giver),"santa_drawn",name=person.full_name))
            ok += 1
        except Exception:
            bad.append(giver)
    await message.answer(f"Qur’a yakunlandi. Xabar yuborildi: {ok}. Yuborilmagan: {len(bad)}.")
