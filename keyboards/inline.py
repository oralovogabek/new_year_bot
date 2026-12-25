from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from utils.translations import tr

def categories(lang, items):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=label, callback_data=f"{prefix}:{value}")]
        for label, prefix, value in items
    ] + [[InlineKeyboardButton(text=tr(lang,"back"), callback_data="home")]])

def quiz_options(options, qid):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=opt, callback_data=f"answer:{qid}:{i}")]
        for i, opt in enumerate(options)
    ])
