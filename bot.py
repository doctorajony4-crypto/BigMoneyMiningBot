from email import message
import time
import asyncio
from datetime import date
from database import add_user, get_balance, get_miners, buy_miner, add_balance, remove_balance, user_exists, get_last_bonus, set_last_bonus, get_last_mining, set_last_mining, set_referrer, get_referrer, get_user_count, get_all_users, get_top_users 
from aiogram import F, Bot, Dispatcher
from aiogram.filters import CommandStart, Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from keyboard import main_menu
from aiogram.types import Message, CallbackQuery


TOKEN = "8651316401:AAHAn0Fkelr73k0YEQAlVMKDL37xEgY8vag"
bot = Bot(token=TOKEN)
dp = Dispatcher()
ADMIN_ID = 8370813725


CHANNELS = [
    "@BigMoneyMiningGroup",
    "@bigmoneyminingbotchannels",
]


async def check_subscription(user_id):
    try:
        for channel in CHANNELS:
            member = await bot.get_chat_member(
                channel,
                user_id
            )

            if member.status not in [
                "member",
                "administrator",
                "creator"
            ]:
                return False

        return True

    except Exception as e:
        print(e)
        return False


@dp.message(CommandStart())
async def start_handler(message: Message):

    subscribed = await check_subscription(
        message.from_user.id
    )

    if not subscribed:

        keyboard = InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(
                        text="📢 Telegram",
                        url="https://t.me/BigMoneyMiningGroup"
                    )
                ],
                [
                    InlineKeyboardButton(
                        text="📢 Telegram",
                        url="https://t.me/bigmoneyminingbotchannels"
                    )
                ],
                [
                    InlineKeyboardButton(
                        text="🌐 Instagram",
                        url="https://www.instagram.com/bigmoneyminingbot?igsh=dm5rbWtiZnU5aXQ1"
                    )
                ],
                [
                    InlineKeyboardButton(
                        text="📺 YouTube",
                        url="https://www.youtube.com/channel/UCAy7Nxao5eEykOlKjwagTWA"
                    )
                ],
                [
                    InlineKeyboardButton(
                        text="✅ Проверить",
                        callback_data="check_sub"
                    )
                ]
            ]
        )

        await message.answer(
            "❌ Для использования бота подпишитесь на канал!",
            reply_markup=keyboard
        )
        return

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



@dp.callback_query(F.data == "check_sub")
async def check_sub(callback: CallbackQuery):

    subscribed = await check_subscription(
        callback.from_user.id
    )

    if subscribed:

        await callback.message.delete()

        await callback.message.answer(
            "✅ Подписка подтверждена!"
        )

    else:

        await callback.answer(
            "❌ Вы не подписаны!",
            show_alert=True
        )


@dp.message(F.text == "💰 Баланс")
async def balance_handler(message: Message):

    user_id = message.from_user.id

    miners = get_miners(user_id)

    now = int(time.time())
    last_mining = get_last_mining(user_id)

    minutes = (now - last_mining) // 60

    if minutes > 0 and miners > 0:

        profit = round(minutes * miners * 0.00964, 6)

        add_balance(user_id, profit)

        set_last_mining(user_id, now)

    balance = get_balance(user_id)

    await message.answer(
        f"💰 Ваш баланс: {balance} монет"
    )


@dp.message(F.text == "👷 Купить шахтёра")
async def buy_miner_handler(message: Message):

    balance = get_balance(message.from_user.id)

    if balance < 1000:
        await message.answer(
            "❌ Недостаточно монет!\n\nСтоимость шахтёра: 1000 монет."
        )
        return

    remove_balance(message.from_user.id, 1000)
    buy_miner(message.from_user.id)

    miners = get_miners(message.from_user.id)
    balance = get_balance(message.from_user.id)

    await message.answer(
        f"⛏ Вы купили шахтёра!\n\n"
        f"👷 Шахтёров: {miners}\n"
        f"💰 Баланс: {balance}"
    )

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

    text = "🏆 ТОП 10 Шахтёров Big Money\n\n"

    medals = ["🥇", "🥈", "🥉"]

    for i, (user_id, miners, balance) in enumerate(top_users):

        if i < 3:
            place = medals[i]
        else:
            place = f"{i+1}."

        text += (
            f"{place} ID: {user_id}\n"
            f"👷 Шахтёров: {miners}\n"
            f"💰 Баланс: {balance}\n\n"
        )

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

    add_balance(message.from_user.id, 10)
    set_last_bonus(message.from_user.id, today)

    await message.answer(
        "🎁 Вы получили ежедневный бонус!\n\n💰 +10 монет"
    )


@dp.message(F.text == "💳 Пополнить баланс")
async def deposit_handler(message: Message):

    await message.answer(
        "💳 Пополнение баланса\n\n"
        "📌 Минимальная сумма пополнения: 1$\n\n"

        "🟠 TRX:\n"
        "TAyD7iAiaeenqoqQVwwvCCbHhSGYrWkdja\n\n"

        "🟢 USDT (TRC20):\n"
        "TAyD7iAiaeenqoqQVwwvCCbHhSGYrWkdja\n\n"

        "🔵 Ethereum (ERC20):\n"
        "0x8d2781cf78a9eca01965d64d623cd01c5bd7da01\n\n"

        "🟡 BTC:\n"
        "1Czsehyx1Nkuy69JAXtLpd678tkCqBbTLs\n\n"

        "После оплаты отправьте администратору:\n\n"
        "1️⃣ Скриншот платежа\n"
        "2️⃣ Ваш Telegram ID\n"
        "3️⃣ Сумму пополнения\n\n"

        "👤 Администратор:\n"
        "@BigMoneyMiningBotAdmin"
    )


withdraw_requests = {}
@dp.message(F.text == "🏦 Вывести средства")
async def withdraw_handler(message: Message):
    withdraw_requests[message.from_user.id] = {
        "step": "amount"
    }

    await message.answer(
        "🏦 Вывод средств\n\n"
        "Отправьте заявку в следующем формате:\n\n"
        "💰 Сумма:\n"
        "💎 Криптовалюта:\n"
        "👛 Кошелёк:\n"
        "Пример:\n"
        "Сумма: 100000\n"
        "Криптовалюта: USDT TRC20\n"
        "Кошелёк: TXXXXXXXXXXXXXXXXX\n"
    )


@dp.message(F.text == "ℹ️ Информация")
async def info_handler(message: Message):

    await message.answer(
        "📊 <b>Информация о проекте Big Money</b>\n\n"
        
        "💵 <b>Курс обмена:</b>\n"
        "• 1000 Coin = 1$\n\n"
        
        "💳 <b>Пополнение:</b>\n"
        "• Минимальная сумма: 1$\n\n"
        
        "🏦 <b>Вывод средств:</b>\n"
        "• Минимальная сумма: 10$\n\n"
        
        "⛏ <b>Майнинг:</b>\n"
        "• 1 Шахтёр = 0.00964 Coin в минуту\n\n"
        
        "🚀 Покупайте шахтёров и увеличивайте свой доход!",
        parse_mode="HTML"
    )


@dp.message(Command("addbalance"))
async def addbalance_handler(message: Message):

    if message.from_user.id != ADMIN_ID:
        await message.answer("❌ У вас нет доступа!")
        return

    try:
        _, user_id, amount = message.text.split()

        add_balance(int(user_id), int(amount))

        await message.answer(
            f"✅ Пользователю {user_id} начислено {amount} монет."
        )

        await bot.send_message(
            int(user_id),
            f"💰 Администратор начислил вам {amount} монет!"
        )

    except Exception as e:
        await message.answer(
            f"❌ Ошибка!\n\nИспользование:\n/addbalance ID СУММА\n\n{e}"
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


@dp.message() 
async def withdraw_process(message: Message):
    user_id = message.from_user.id

    if user_id not in withdraw_requests:
        return

    try:
        lines = message.text.split("\n")

        amount_line = lines[0]
        amount = int(amount_line.replace("Сумма:", "").strip())

        if amount < 10000:
            await message.answer(
                "❌ Минимальная сумма вывода: 10000 монет!"
            )
            return

        balance = get_balance(user_id)

        if amount > balance:
            await message.answer(
                f"❌ Недостаточно средств!\n\n"
                f"💰 Ваш баланс: {balance}"
            )
            return
  

        remove_balance(user_id, amount)

        await bot.send_message(
            ADMIN_ID,
            f"🏦 Новая заявка на вывод\n\n"
            f"🆔 Telegram ID пользователя: {user_id}\n"
            f"💰 Сумма вывода: {amount}\n\n"
            f"{message.text}"
        )

        await message.answer(
             "✅ Заявка отправлена администратору.\n\n"
             "⏳ Ожидайте обработки."
        )

        del withdraw_requests[user_id]
    except Exception as e:
        await message.answer(
            "❌ Неверный формат заявки!\n\n"
            "Пример:\n"
            "Сумма: 20000\n"
            "Криптовалюта: USDT TRC20\n"
            "Кошелёк: TXXXXXXX\n"
        )


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())