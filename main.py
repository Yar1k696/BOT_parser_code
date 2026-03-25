import asyncio
import logging
from email.policy import default
from math import lgamma
from multiprocessing.connection import answer_challenge

from aiogram.types import CallbackQuery
from aiogram import Bot, Dispatcher, types
from aiogram.filters import CommandStart, CommandObject, Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from dotenv import load_dotenv
import os
import re
import imaplib
import email
from bs4 import BeautifulSoup
from email.header import decode_header
from proto.marshal.compat import message

load_dotenv()

TOKEN = os.getenv('TOKEN')
BOT_PASSWORD = os.getenv('BOT_PASSWORD')
GMAIL_USER = os.getenv('GMAIL_USER')
GMAIL_PASSWORD = os.getenv('GMAIL_PASSWORD')
bot = Bot(token=TOKEN)

dp = Dispatcher()


@dp.message(CommandStart())
async def ask_password(message: types.Message):
    await message.answer('введи пароль')


@dp.message()
async def passwoed(message: types.Message):
    if message.text == BOT_PASSWORD:
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text='Натисні Мене', callback_data='btn')]])

        await message.answer('пивіт', reply_markup=keyboard)
    else:
        await message.answer('Пароль не вірний')


@dp.callback_query(lambda c: c.data == 'btn')
async def pars_email(callback: CallbackQuery):
    await callback.answer()
    await callback.message.answer('запуск парсера')

    result = await parsing()
    await callback.message.answer(result)


async def parsing():
    mail = imaplib.IMAP4_SSL('imap.gmail.com')
    status, _ = mail.login(GMAIL_USER, GMAIL_PASSWORD)
    if status != 'OK':
        return 'Пароль чи емейл неправильний'

    mail.select('inbox')

    status, message = mail.search(None, 'FROM "recrut@police.gov.ua"')
    #  Отримуємо ID листів і беремо, наприклад, останній
    mail_ids = message[0].split()

    # перевирка чы лист не порожний
    if mail_ids:
        last_id = mail_ids[-1]
        # завантажуемо дани листа
        status, data = mail.fetch(last_id, '(RFC822)')
        data = data[0][1]
        msg = email.message_from_bytes(data)

        if msg.is_multipart():
            payload = msg.get_payload(0).get_payload()
        else:
            payload = msg.get_payload()

        soup = BeautifulSoup(payload, 'html.parser')
        text = soup.get_text()
        re_code = re.search(r'\b\d{6}\b', text)
        if re_code:
            return re_code.group()
        return 'Код не знайдено'


async def main():
    await dp.start_polling(bot)


if __name__ == '__main__':
    asyncio.run(main())
