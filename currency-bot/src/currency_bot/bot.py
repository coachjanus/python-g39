import asyncio
import os
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandStart
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message, CallbackQuery
import aiohttp
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN", "")

NBU_API_URL = (
    "https://bank.gov.ua"
    "/NBUStatService/v1/statdirectory/exchange?json"
)

dp = Dispatcher()

def get_currencies_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🇺🇸 USD", callback_data="rate:USD"),
                InlineKeyboardButton(text="🇪🇺 EUR", callback_data="rate:EUR"),
                InlineKeyboardButton(text="🇵🇱 PLN", callback_data="rate:PLN"),
            ]
        ]
    )

async def get_nbu_rate(currency_code: str) -> dict | None:
    code = currency_code.strip().upper()
    async with aiohttp.ClientSession() as session:
        async with session.get(NBU_API_URL, timeout=aiohttp.ClientTimeout(total=10)) as resp:
            if resp.status != 200:
                return None
            data = await resp.json()
            for item in data:
                if item.get("cc") == code:
                    return item
    return None



# Обробляємо команду /hello
@dp.message(Command("hello"))
async def cmd_hello(message: Message) -> None:
    await message.answer(
            "Привіт! Я твій бот.\n"
            "Використовуй команду /help, щоб побачити мої можливості."
            "або використай команду <code>/rate USD</code>.",
            # parse_mode="HTML",
            reply_markup=get_currencies_keyboard(),
        )
    
# Обробляємо команду /help
@dp.message(Command("help"))
async def cmd_help(message: Message) -> None:
    await message.answer(
        "Ось що я можу зробити:\n"
        "/start - Почати спілкування зі мною\n"
        "/help - Дізнатися, що я вмію\n"
        "Також я відповім на твої запити!",
        parse_mode="HTML",
    )

@dp.message(CommandStart())
async def cmd_start(message: Message) -> None:
    await message.answer(
        "Привіт! Надішли код валюти (наприклад, <code>USD</code>, <code>EUR</code>, <code>PLN</code>) "
        "або використай команду <code>/rate USD</code>.",
        # parse_mode="HTML",
        reply_markup=get_currencies_keyboard()
    )


@dp.message(Command("rate"))
async def cmd_rate(message: Message) -> None:
    parts = (message.text or "").split(maxsplit=1)
    if len(parts) < 2:
        await message.answer("Вкажи код валюти, наприклад: <code>/rate USD</code>", parse_mode="HTML")
        return
    await send_rate(message, parts[1])


@dp.message(F.text)
async def handle_currency_text(message: Message) -> None:
    text = (message.text or "").strip()
    if len(text) == 3 and text.isalpha():
        await send_rate(message, text)
    else:
        await message.answer(
            "Надішли 3-літерний код валюти, наприклад <code>USD</code> або <code>EUR</code>.", 
            # parse_mode="HTML",
            reply_markup=get_currencies_keyboard(),
            )

@dp.callback_query(F.data.startswith("rate:"))
async def handle_currency_callback(callback: CallbackQuery) -> None:
    currency_code = (callback.data or "").split(":", maxsplit=1)[1]
    await callback.answer()
    if callback.message:
        await send_rate(callback.message, currency_code)


async def send_rate(message: Message, currency_code: str) -> None:
    item = await get_nbu_rate(currency_code)
    if not item:
        await message.answer(f"Не знайшов курс для валюти <b>{currency_code.upper()}</b>.", parse_mode="HTML")
        return

    name = item.get("txt")
    cc = item.get("cc")
    rate = item.get("rate")
    exchangedate = item.get("exchangedate")

    await message.answer(
        f"💱 <b>{name} ({cc})</b>\n"
        f"Курс НБУ: <b>{rate:.4f} грн</b>\n"
        f"Дата: {exchangedate}",
        # parse_mode="HTML",
        reply_markup=get_currencies_keyboard(),
    )

# Спрацює лише на текст "Привіт" у приватному чаті
@dp.message(F.chat.type == "private", F.text.lower() == "привіт")
async def greet_user(message: Message):
   await message.answer("Вітаю! Чим можу допомогти?")


async def main() -> None:
    if not TOKEN:
        raise RuntimeError("Не задано BOT_TOKEN у змінному оточенні або .env")
    bot = Bot(token=TOKEN)
    await dp.start_polling(bot)

def app() -> None:
    asyncio.run(main())

if __name__ == "__main__":
    app()