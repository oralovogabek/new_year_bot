from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message
from database import (get_language,get_user_counts,get_broadcast_users,set_blocked,
                      add_content,list_content,delete_content)
from keyboards.admin import admin_menu
from utils.translations import tr
from config import ADMIN_ID

router = Router()
PENDING = {}

def is_admin(uid): return uid == ADMIN_ID

@router.message(Command("admin"))
async def admin(message: Message):
    if not is_admin(message.from_user.id):
        await message.answer(tr("uz","admin_only")); return
    lang = await get_language(message.from_user.id)
    await message.answer(tr(lang,"admin"),reply_markup=admin_menu(lang))

@router.message(Command("block"))
async def block(message: Message):
    if not is_admin(message.from_user.id): return
    try: uid=int(message.text.split()[1])
    except (IndexError,ValueError):
        await message.answer("/block TELEGRAM_ID"); return
    await set_blocked(uid,True); await message.answer("Foydalanuvchi bloklandi.")

@router.message(Command("unblock"))
async def unblock(message: Message):
    if not is_admin(message.from_user.id): return
    try: uid=int(message.text.split()[1])
    except (IndexError,ValueError):
        await message.answer("/unblock TELEGRAM_ID"); return
    await set_blocked(uid,False); await message.answer("Blokdan chiqarildi.")

@router.message(F.text.in_({"📊 Statistika","📊 Статистика","📊 Statistics"}))
async def stats(message: Message):
    if not is_admin(message.from_user.id): return
    total,today,active,blocked=await get_user_counts()
    await message.answer(f"📊 Jami: {total}\nBugun: {today}\nFaol: {active}\nBloklangan: {blocked}")

@router.message(F.text.in_({"👥 Foydalanuvchilar","👥 Пользователи","👥 Users"}))
async def users(message: Message):
    if not is_admin(message.from_user.id): return
    await message.answer("Foydalanuvchilar ro‘yxati statistikada ko‘rsatiladi. Bloklash: /block ID")

@router.message(F.text.in_({"📢 Xabar yuborish","📢 Рассылка","📢 Broadcast"}))
async def broadcast_start(message: Message):
    if not is_admin(message.from_user.id): return
    PENDING[message.from_user.id] = "broadcast"
    await message.answer("Yuboriladigan matnni yuboring. Bekor qilish: /cancel")

@router.message(F.text.in_({"🎅 Tabrik qo‘shish","🎅 Добавить поздравление","🎅 Add greeting"}))
async def add_greeting_start(message: Message):
    if not is_admin(message.from_user.id): return
    PENDING[message.from_user.id] = "greeting"
    await message.answer("Format: category|language|text\nMasalan: friend|uz|Yangi yilingiz muborak!")

@router.message(F.text.in_({"🎁 Sovg‘a qo‘shish","🎁 Добавить подарок","🎁 Add gift"}))
async def add_gift_start(message: Message):
    if not is_admin(message.from_user.id): return
    PENDING[message.from_user.id] = "gift"
    await message.answer("Format: category|language|idea\nMasalan: friend|uz|Kitob")

@router.message(F.text.in_({"🗑 Kontentni o‘chirish","🗑 Удалить контент","🗑 Delete content"}))
async def delete_start(message: Message):
    if not is_admin(message.from_user.id): return
    PENDING[message.from_user.id] = "delete"
    await message.answer("Format: greetings|ID yoki gifts|ID")

@router.message(Command("cancel"))
async def cancel(message: Message):
    PENDING.pop(message.from_user.id,None)
    await message.answer("Bekor qilindi.")

@router.message(lambda m: m.from_user and isinstance(PENDING.get(m.from_user.id), str))
async def admin_input(message: Message):
    if not is_admin(message.from_user.id): return
    action=PENDING.pop(message.from_user.id)
    text=message.text or ""
    if action=="broadcast":
        PENDING[message.from_user.id]=("confirm",text)
        await message.answer("Tasdiqlash uchun /confirm, bekor qilish uchun /cancel")
    elif action in ("greeting","gift"):
        try:
            category,lang,value=[x.strip() for x in text.split("|",2)]
            if lang not in ("uz","ru","en") or not category or not value: raise ValueError
            await add_content("greetings" if action=="greeting" else "gift_ideas",category,lang,value)
            await message.answer("Kontent qo‘shildi.")
        except ValueError:
            await message.answer("Format xato. Masalan: friend|uz|Matn")
    elif action=="delete":
        try:
            table,item=text.split("|",1); item_id=int(item)
            if table not in ("greetings","gifts"): raise ValueError
            await delete_content("greetings" if table=="greetings" else "gift_ideas",item_id)
            await message.answer("O‘chirildi.")
        except ValueError:
            await message.answer("Format: greetings|ID yoki gifts|ID")

@router.message(Command("confirm"))
async def confirm(message: Message):
    if not is_admin(message.from_user.id): return
    item=PENDING.pop(message.from_user.id,None)
    if not isinstance(item,tuple) or item[0]!="confirm":
        await message.answer("Tasdiqlash uchun faol xabar yo‘q."); return
    text=item[1]; ok=bad=0
    from aiogram.exceptions import TelegramForbiddenError, TelegramBadRequest
    for uid in await get_broadcast_users():
        try: await message.bot.send_message(uid,text); ok+=1
        except Exception: bad+=1
    await message.answer(f"Yakunlandi. Yuborildi: {ok}, xato: {bad}")
