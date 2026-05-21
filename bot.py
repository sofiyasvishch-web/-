import asyncio
import logging
import uuid
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import (
    Message,
    InlineQuery,
    InlineQueryResultArticle,
    InputTextMessageContent,
    CallbackQuery,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.exceptions import TelegramBadRequest
from config import BOT_TOKEN, WAIT_TIME
from cipher import encode, decode

logging.basicConfig(level=logging.INFO)
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


def secret_keyboard(text: str):
    builder = InlineKeyboardBuilder()
    builder.button(text="🔐 Зашифровать", callback_data=f"encrypt:{text}")
    builder.button(text="🔓 Расшифровать", callback_data=f"decrypt:{text}")
    builder.button(text="💣 Удалить через 10 сек", callback_data=f"selfdestruct:{text}:10")
    builder.adjust(1)
    return builder.as_markup()


async def self_destruct(chat_id: int, message_id: int, delay: int):
    await asyncio.sleep(delay)
    try:
        await bot.delete_message(chat_id, message_id)
    except TelegramBadRequest:
        pass


@dp.message(Command("start"))
async def start_cmd(message: Message):
    await message.answer(
        "🔐 Secret Cipher Bot\n\n"
        "Функции:\n"
        "- Шифрование\n"
        "- Дешифрование\n"
        "- Самоуничтожение\n"
        "- Inline режим\n\n"
        "Пример:\n"
        "@ВашБот секретное сообщение"
    )


@dp.message(Command("decode"))
async def decode_cmd(message: Message):
    text = ""
    if message.reply_to_message and message.reply_to_message.text:
        text = message.reply_to_message.text
    elif message.text:
        parts = message.text.split(maxsplit=1)
        if len(parts) > 1:
            text = parts[1]

    if not text:
        await message.answer("Используйте /decode в ответ на сообщение или /decode текст")
        return

    decoded = decode(text)
    await message.answer(f"🔓 <code>{decoded}</code>")


@dp.inline_query()
async def inline_handler(inline_query: InlineQuery):
    query = inline_query.query.strip()
    if not query:
        return

    results = [
        InlineQueryResultArticle(
            id=str(uuid.uuid4()),
            title="Секретное сообщение",
            description="Отправить зашифрованное сообщение",
            input_message_content=InputTextMessageContent(
                message_text=query
            ),
            reply_markup=secret_keyboard(query),
        )
    ]

    await inline_query.answer(
        results=results,
        cache_time=1
    )


@dp.callback_query(F.data.startswith("encrypt:"))
async def encrypt_callback(callback: CallbackQuery):
    text = callback.data.split(":", 1)[1]
    encrypted = encode(text)
    try:
        await callback.message.edit_text(encrypted)
    except TelegramBadRequest:
        pass

    await callback.answer("🔐 Сообщение зашифровано")


@dp.callback_query(F.data.startswith("decrypt:"))
async def decrypt_callback(callback: CallbackQuery):
    text = callback.data.split(":", 1)[1]
    decrypted = decode(text)
    try:
        await callback.message.edit_text(f"🔓 {decrypted}")
    except TelegramBadRequest:
        pass

    await callback.answer("🔓 Сообщение расшифровано")


@dp.callback_query(F.data.startswith("selfdestruct:"))
async def selfdestruct_callback(callback: CallbackQuery):
    parts = callback.data.split(":")
    text = parts[1]
    delay = int(parts[2])
    try:
        await callback.message.edit_text(text)
    except TelegramBadRequest:
        pass

    asyncio.create_task(
        self_destruct(
            callback.message.chat.id,
            callback.message.message_id,
            delay,
        )
    )

    await callback.answer(f"💣 Удаление через {delay} сек")


async def main():
    me = await bot.get_me()
    logging.info(f"Запуск бота @{me.username}")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())