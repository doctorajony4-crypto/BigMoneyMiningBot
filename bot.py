import time
import asyncio
from datetime import date
from database import add_user, get_balance, get_miners, buy_miner, add_balance, remove_balance, user_exists, get_last_bonus, set_last_bonus, get_last_mining, set_last_mining, set_referrer, get_referrer, get_user_count, get_all_users, get_top_users 
from aiogram import F, Bot, Dispatcher
from aiogram.filters import CommandStart, Command
from aiogram.types import Message
from keyboard import main_menu

TOKEN = "8651316401:AAHak7dmEJtxacxIPT8niJmAGAuDA61-vKk"
bot = Bot(token=TOKEN)
dp = Dispatcher()
ADMIN_ID = 8370813725


@dp.message(CommandStart())
async def start_handler(message: Message):

    user_id = message.from_user.id

    if not user_exists(user_id):

        add_user(user_id)
        add_balance(user_id, 1000)
        set_last_mining(user_id, int(time.time()))

        args = message.text.split()

        if len(args) > 1:

            referrer_id = int(args[1])

            if referrer_id != user_id:

                set_referrer(user_id, referrer_id)

                add_balance(referrer_id, 100)
                add_balance(user_id, 500)

    await message.answer(
        "💰 Добро пожаловать в Big Money!\n\nВыберите действие:",
        reply_markup=main_menu
    )


@dp.message(F.text == "💰 Баланс")
async def balance_handler(message: Message):

    user_id = message.from_user.id

    miners = get_miners(user_id)

    now = int(time.time())
    last_mining = get_last_mining(user_id)

    minutes = (now - last_mining) // 60

    if minutes > 0 and miners > 0:
        profit = minutes * miners

        add_balance(user_id, profit)

        set_last_mining(user_id, now)

    balance = get_balance(user_id)

    await message.answer(
        f"💰 Ваш баланс: {balance} монет"
    )


@dp.message(F.text == "👷 Купить шахтёра")
async def miner_handler(message: Message):

    balance = get_balance(message.from_user.id)

    if balance < 100:
        await message.answer(
            "❌ Недостаточно монет!\n\nСтоимость шахтёра: 100 монет."
        )
        return

    remove_balance(message.from_user.id, 100)
    buy_miner(message.from_user.id)

    miners = get_miners(message.from_user.id)
    balance = get_balance(message.from_user.id)

    await message.answer(
        f"⛏ Вы купили шахтёра!\n\n"
        f"👷 Шахтёров: {miners}\n"
        f"💰 Баланс: {balance}"
    )

    buy_miner(message.from_user.id)

    miners = get_miners(message.from_user.id)

    await message.answer(
        f"⛏ Вы купили шахтёра!\n\n👷 Всего шахтёров: {miners}"
    )
    
    
@dp.message(F.text == "📊 Статистика")
async def stats_handler(message: Message):
    miners = get_miners(message.from_user.id)
    balance = get_balance(message.from_user.id)

    await message.answer(
        f"📊 Ваша статистика\n\n"
        f"💰 Баланс: {balance} монет\n"
        f"👷 Шахтёров: {miners}"
    )


@dp.message(F.text == "👑 Админ панель")
async def admin_panel(message: Message):

    if message.from_user.id != ADMIN_ID:
        await message.answer("❌ У вас нет доступа!")
        return

    await message.answer(
        "👑 Админ панель\n\n"
        "Команды:\n"
        "/users - количество пользователей"
    )


@dp.message(Command("users"))
async def users_handler(message: Message):

    if message.from_user.id != ADMIN_ID:
        return

    users = get_user_count()

    await message.answer(
        f"👥 Пользователей в боте: {users}"
    )


@dp.message(Command("users"))
async def users_handler(message: Message):

    if message.from_user.id != ADMIN_ID:
        return

    users = get_user_count()

    await message.answer(
        f"👥 Пользователей в боте: {users}"
    )


# MANA SHU YERGA QO'YING ⬇️

@dp.message(Command("send"))
async def send_handler(message: Message):

    if message.from_user.id != ADMIN_ID:
        return

    text = message.text.replace("/send", "").strip()

    if not text:
        await message.answer(
            "Использование:\n/send Ваш текст"
        )
        return

    users = get_all_users()

    sent = 0

    for user in users:
        try:
            await bot.send_message(user[0], text)
            sent += 1
        except:
            pass

    await message.answer(
        f"✅ Сообщение отправлено: {sent} пользователям"
    )


@dp.message(Command("top"))
async def top_handler(message: Message):

    top_users = get_top_users()

    text = "🏆 ТОП 10 игроков\n\n"

    place = 1

    for user_id, balance in top_users:
        text += (
            f"{place}. ID: {user_id}\n"
            f"💰 Баланс: {balance}\n\n"
        )
        place += 1

    await message.answer(text)


@dp.message(F.text == "🏆 ТОП Игроков")
async def top_button_handler(message: Message):

    top_users = get_top_users()

    text = "🏆 ТОП 10 игроков\n\n"

    place = 1

    for user_id, balance in top_users:
        text += (
            f"{place}. ID: {user_id}\n"
            f"💰 Баланс: {balance}\n\n"
        )
        place += 1

    await message.answer(text)    


async def main():
    await dp.start_polling(bot)


@dp.message(F.text == "👥 Реферальная система")
async def referral_handler(message: Message):

    user_id = message.from_user.id

    referral_link = f"https://t.me/BigMoneyMiningBot?start={user_id}"

    await message.answer(
        f"👥 Ваша реферальная ссылка:\n\n{referral_link}\n\n"
        f"💰 За каждого приглашённого друга: +100 монет"
    )


@dp.message(F.text == "🎁 Ежедневный бонус")
async def bonus_handler(message: Message):

    today = str(date.today())
    last_bonus = get_last_bonus(message.from_user.id)

    if last_bonus == today:
        await message.answer(
            "❌ Сегодня вы уже получили бонус!"
        )
        return

    add_balance(message.from_user.id, 500)
    set_last_bonus(message.from_user.id, today)

    await message.answer(
        "🎁 Вы получили ежедневный бонус!\n\n💰 +500 монет"
    )


@dp.message(F.text == "💳 Пополнить баланс")
async def deposit_handler(message: Message):

    await message.answer(
        "💳 Пополнение баланса\n\n"
        "Для пополнения обратитесь к администратору.\n\n"
        "👤 Администратор: @BigMoneyMiningBot"
    )


@dp.message(F.text == "🏦 Вывести средства")
async def withdraw_handler(message: Message):

    user_id = message.from_user.id
    balance = get_balance(user_id)

    if balance < 1000:
        await message.answer(
            "❌ Минимальный вывод: 1000 монет"
        )
        return

    await bot.send_message(
        ADMIN_ID,
        f"💸 Новая заявка на вывод\n\n"
        f"👤 ID: {user_id}\n"
        f"💰 Баланс: {balance} монет"
    )

    await message.answer(
        "✅ Заявка отправлена администратору"
    )


@dp.message(Command("addbalance"))
async def addbalance_handler(message: Message):

    if message.from_user.id != ADMIN_ID:
        return

    try:
        _, user_id, amount = message.text.split()

        add_balance(int(user_id), int(amount))

        await message.answer(
            f"✅ Пользователю {user_id} начислено {amount} монет"
        )

    except:
        await message.answer(
            "Использование:\n/addbalance ID СУММА"
        )


@dp.message(Command("removebalance"))
async def removebalance_handler(message: Message):

    if message.from_user.id != ADMIN_ID:
        return

    try:
        _, user_id, amount = message.text.split()

        remove_balance(int(user_id), int(amount))

        await message.answer(
            f"✅ У пользователя {user_id} списано {amount} монет"
        )

    except:
        await message.answer(
            "Использование:\n/removebalance ID СУММА"
        )            


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())


