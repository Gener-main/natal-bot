import asyncio
from aiogram import Router, F, Bot
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message
from sqlalchemy import select
from app.config import settings
from app.db.session import SessionLocal
from app.db.models import User, Order
from app.keyboards.inline import payment_kb
from app.services.payments import create_payment, get_payment_status
from app.services.generator import generate_report

router = Router()


async def create_order_and_payment(telegram_id: int):
    async with SessionLocal() as session:
        user = await session.get(User, telegram_id)
        if not user or not user.birth_date or not user.birth_city:
            return None, None, "Сначала заполни данные через /start"

        order = Order(telegram_id=telegram_id, amount=settings.PRICE_RUB, status="created")
        session.add(order)
        await session.flush()

        payment_id, url = create_payment(
            amount=settings.PRICE_RUB,
            description=f"Натальный разбор #{order.id}",
            metadata={"order_id": order.id, "telegram_id": telegram_id}
        )

        order.payment_id = payment_id
        order.status = "pending"
        await session.commit()
        return order.id, url, None


@router.callback_query(F.data == "buy")
async def buy_callback(call: CallbackQuery, bot: Bot):
    order_id, url, error = await create_order_and_payment(call.from_user.id)
    if error:
        await call.message.answer(error)
        await call.answer()
        return

    await call.message.answer(
        "Оплати разбор по кнопке ниже 👇\nПосле оплаты нажми «Проверить оплату».",
        reply_markup=payment_kb(url)
    )
    await call.answer()


@router.message(Command("buy"))
async def buy_command(message: Message):
    order_id, url, error = await create_order_and_payment(message.from_user.id)
    if error:
        await message.answer(error)
        return
    await message.answer("Оплати разбор по кнопке ниже 👇", reply_markup=payment_kb(url))


async def find_last_order(telegram_id: int):
    async with SessionLocal() as session:
        result = await session.execute(
            select(Order)
            .where(Order.telegram_id == telegram_id)
            .order_by(Order.id.desc())
            .limit(1)
        )
        return result.scalar_one_or_none()


async def complete_order_if_paid(bot: Bot, telegram_id: int):
    async with SessionLocal() as session:
        result = await session.execute(
            select(Order)
            .where(Order.telegram_id == telegram_id)
            .order_by(Order.id.desc())
            .limit(1)
        )
        order = result.scalar_one_or_none()
        if not order or not order.payment_id:
            return "Платёж не найден. Нажми /buy."

        status = get_payment_status(order.payment_id)
        if status != "succeeded":
            order.status = status
            await session.commit()
            return f"Платёж пока не оплачен. Текущий статус: {status}"

        if order.report:
            return "Оплата уже подтверждена. Твой разбор:\n\n" + order.report

        user = await session.get(User, telegram_id)
        order.status = "succeeded"
        await session.commit()

    await bot.send_message(telegram_id, "✅ Оплата прошла. Генерирую полный разбор...")

    report = await generate_report(user.birth_date, user.birth_time or "не знаю", user.birth_city)

    async with SessionLocal() as session:
        order = await session.get(Order, order.id)
        order.report = report
        order.status = "completed"
        await session.commit()

    return "Готово 🔮\n\n" + report


@router.callback_query(F.data == "check_payment")
async def check_payment_callback(call: CallbackQuery, bot: Bot):
    text = await complete_order_if_paid(bot, call.from_user.id)
    await call.message.answer(text)
    await call.answer()


@router.message(Command("status"))
async def status_command(message: Message, bot: Bot):
    text = await complete_order_if_paid(bot, message.from_user.id)
    await message.answer(text)
