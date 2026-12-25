from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from utils.translations import tr

def admin_menu(lang):
    return ReplyKeyboardMarkup(keyboard=[
        [KeyboardButton(text=tr(lang,"stats")), KeyboardButton(text=tr(lang,"users"))],
        [KeyboardButton(text=tr(lang,"broadcast"))],
        [KeyboardButton(text=tr(lang,"add_greeting")), KeyboardButton(text=tr(lang,"add_gift"))],
        [KeyboardButton(text=tr(lang,"delete"))],
        [KeyboardButton(text=tr(lang,"back"))]
    ], resize_keyboard=True)
