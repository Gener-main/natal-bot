from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def start_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔮 Начать разбор", callback_data="start_form")]
    ])


def hook_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="😳 Да, это про меня", callback_data="hook_yes")],
        [InlineKeyboardButton(text="🤔 Не совсем", callback_data="hook_no")],
    ])


def buy_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💳 Купить полный разбор", callback_data="buy")]
    ])


def payment_kb(url: str):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💳 Оплатить", url=url)],
        [InlineKeyboardButton(text="✅ Проверить оплату", callback_data="check_payment")]
    ])
