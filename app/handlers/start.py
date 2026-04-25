from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from sqlalchemy import select
from app.db.session import SessionLocal
from app.db.models import User
from app.keyboards.inline import start_kb, hook_kb, buy_kb

router = Router()


@router.message(Command("start"))
async def cmd_start(message: Message):
    async with SessionLocal() as session:
        user = await session.get(User, message.from_user.id)
        if not user:
            user = User(
                telegram_id=message.from_user.id,
                username=message.from_user.username,
                state=None
            )
            session.add(user)
            await session.commit()

    await message.answer(
        "Привет 👋\n\nЯ сделаю персональный натальный разбор: характер, деньги, отношения и твои повторяющиеся сценарии.\n\nНачнём?",
        reply_markup=start_kb()
    )


@router.callback_query(F.data == "start_form")
async def start_form(call: CallbackQuery):
    async with SessionLocal() as session:
        user = await session.get(User, call.from_user.id)
        user.state = "birth_date"
        await session.commit()
    await call.message.answer("📅 Введи дату рождения. Пример: 21.04.1987")
    await call.answer()


@router.message(Command("reset"))
async def reset(message: Message):
    async with SessionLocal() as session:
        user = await session.get(User, message.from_user.id)
        if user:
            user.birth_date = None
            user.birth_time = None
            user.birth_city = None
            user.state = "birth_date"
            await session.commit()
    await message.answer("Ок, начинаем заново. Введи дату рождения: 21.04.1987")


@router.message()
async def collect_data(message: Message):
    async with SessionLocal() as session:
        user = await session.get(User, message.from_user.id)
        if not user:
            user = User(telegram_id=message.from_user.id, username=message.from_user.username, state="birth_date")
            session.add(user)
            await session.commit()

        if user.state == "birth_date":
            user.birth_date = message.text.strip()
            user.state = "birth_time"
            await session.commit()
            await message.answer("⏰ Теперь время рождения. Если не знаешь — напиши: не знаю")
            return

        if user.state == "birth_time":
            user.birth_time = message.text.strip()
            user.state = "birth_city"
            await session.commit()
            await message.answer("🌍 Город рождения?")
            return

        if user.state == "birth_city":
            user.birth_city = message.text.strip()
            user.state = "ready_to_buy"
            await session.commit()

            await message.answer(
                "🔍 Я собрал данные и вижу главный вектор:\n\n"
                "ты человек, который многое тащит на себе, но часто недооценивает собственную цену. "
                "Отсюда могут повторяться сценарии: много отдаёшь, долго терпишь, потом резко выгораешь.\n\n"
                "Знакомо?",
                reply_markup=hook_kb()
            )
            return

        await message.answer("Нажми /start, чтобы начать разбор.")


@router.callback_query(F.data.in_({"hook_yes", "hook_no"}))
async def sell(call: CallbackQuery):
    await call.message.answer(
        "Полный разбор покажет:\n\n"
        "— деньги и работу\n"
        "— отношения\n"
        "— сильные стороны\n"
        "— слабые сценарии\n"
        "— что сделать в ближайший месяц\n\n"
        "Стоимость: 990 ₽",
        reply_markup=buy_kb()
    )
    await call.answer()
