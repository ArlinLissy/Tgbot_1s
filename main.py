#Импортирование всех нужных библиотек
from dotenv import load_dotenv
import os
from mistralai import Mistral

import asyncio
import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.types import Message
from aiogram.filters import CommandStart, Command
from aiogram.methods import DeleteWebhook
from env import Tg_bot_token, mistral_api_key

load_dotenv()

#чтение токенов из переменных окружений
bot_token = os.getenv('TG_BOT_TOKEN')  # Токен бота
api_key = os.getenv('MISTRAL_API_KEY')  # API-ключ

chat_history = {} #Список для хранения истории сообщений каждого чата

logging.basicConfig(level=logging.INFO)
bot = Bot(bot_token)

model = 'mistral-large-latest'
client = Mistral(api_key=api_key)
dp = Dispatcher()

# обработчик команды start
@dp.message(CommandStart())
async def cmd_start(message: Message):
    await message.reply("как дела?")

# обработчик команды help
@dp.message(Command('/help'))
async def cmd_help(message: Message):
    await message.answer('Чем я могу помочь?')

# обработчик любого текстового сообщения
@dp.message(F.text)
async def filter_message(message: Message):
    chat_id = message.chat.id

    #если чат новый, инцилизируем историю
    if chat_id not in chat_history:
        chat_history[chat_id] = [
        {
            "role": "system",
            "content": "Ты полезный ассистент, отвечай кратко и по делу",
        }
    ]

    #добавляем сообщение пользователя в историю
    chat_history[chat_id].append({
        "role": "user",
        "content": message.text
    })
    #отправлям запрос в Mistral с полной историей чата
    chat_response = client.chat.complete(
        model = model,
        messages = chat_history[chat_id]
    )
    #получаем ответ и добавляем его в историю
    response_text = chat_response.choices[0].message.content
    chat_history[chat_id].append({
        "role": "assistant",
        "content": response_text
    })

    if len(chat_history[chat_id]) > 10:
        chat_history[chat_id] = [chat_history[chat_id][0]] + chat_history[chat_id][-9:]

    #отправляем ответ
    await message.answer(response_text, parse_mode = "Markdown")

async def main():
    await bot(DeleteWebhook(drop_pending_updates=True))
    await dp.start_polling(bot)

if __name__ == '__main__':
    asyncio.run(main())
