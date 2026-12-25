from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from utils.translations import tr

def main_menu(lang):
    rows = [
        [KeyboardButton(text=tr(lang,"greetings")), KeyboardButton(text=tr(lang,"countdown"))],
        [KeyboardButton(text=tr(lang,"gifts")), KeyboardButton(text=tr(lang,"quiz"))],
        [KeyboardButton(text=tr(lang,"santa")), KeyboardButton(text=tr(lang,"wishes"))],
        [KeyboardButton(text=tr(lang,"facts")), KeyboardButton(text=tr(lang,"language"))],
        [KeyboardButton(text=tr(lang,"about"))]
    ]
    return ReplyKeyboardMarkup(keyboard=rows, resize_keyboard=True)

def language_keyboard():
    return ReplyKeyboardMarkup(keyboard=[
        [KeyboardButton(text="🇺🇿 O‘zbekcha"), KeyboardButton(text="🇷🇺 Русский")],
        [KeyboardButton(text="🇬🇧 English")]
    ], resize_keyboard=True)
