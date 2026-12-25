from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from database import get_language, save_quiz_result
from utils.helpers import load_json
from utils.translations import tr
import random

router = Router()
SESSIONS = {}

@router.message(F.text.in_({"🎮 Yangi yil testi","🎮 Новогодняя викторина","🎮 New Year quiz"}))
async def quiz_start(message: Message):
    lang = await get_language(message.from_user.id)
    qs = load_json("quiz.json")[lang][:]
    random.shuffle(qs)
    SESSIONS[message.from_user.id] = {"qs":qs[:10],"index":0,"score":0}
    await send_question(message, lang)

async def send_question(message, lang):
    session = SESSIONS[message.from_user.id]
    q = session["qs"][session["index"]]
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=a, callback_data=f"answer:{i}") for i,a in enumerate(q["options"])]
    ])
    await message.answer(tr(lang,"question",n=session["index"]+1,total=len(session["qs"]),q=q["question"]), reply_markup=kb)

@router.callback_query(F.data.startswith("answer:"))
async def answer(callback: CallbackQuery):
    uid = callback.from_user.id
    lang = await get_language(uid)
    session = SESSIONS.get(uid)
    if not session:
        await callback.answer("Session expired", show_alert=True); return
    choice = int(callback.data.split(":")[1])
    q = session["qs"][session["index"]]
    if choice == q["answer"]:
        session["score"] += 1
        result = tr(lang,"correct")
    else:
        result = tr(lang,"wrong",answer=q["options"][q["answer"]])
    await callback.answer()
    await callback.message.edit_reply_markup(reply_markup=None)
    await callback.message.answer(result)
    session["index"] += 1
    if session["index"] >= len(session["qs"]):
        await save_quiz_result(uid,session["score"],len(session["qs"]))
        await callback.message.answer(tr(lang,"quiz_done",score=session["score"],total=len(session["qs"])))
        del SESSIONS[uid]
    else:
        await send_question(callback.message,lang)
