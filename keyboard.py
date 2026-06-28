from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

main_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="💰 Баланс")],
        [KeyboardButton(text="👷 Купить шахтёра")],
        [KeyboardButton(text="💳 Пополнить баланс")],
        [KeyboardButton(text="🎁 Ежедневный бонус")],
        [KeyboardButton(text="👥 Реферальная система")],
        [KeyboardButton(text="🏦 Вывести средства")],
        [KeyboardButton(text="📊 Статистика")],
        [KeyboardButton(text="🏆 ТОП Игроков")],
        [KeyboardButton(text="👑 Админ панель")],
        [KeyboardButton(text="ℹ️ Информация")]
    ],
    resize_keyboard=True
)

