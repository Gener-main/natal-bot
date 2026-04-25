# Natal Bot MVP

Telegram-бот для продажи натального разбора:
- сбор даты/времени/города рождения;
- бесплатный крючок;
- платная ссылка YooKassa;
- проверка платежа;
- генерация персонального разбора через OpenAI;
- сохранение пользователей/заказов в PostgreSQL.

## Быстрый запуск

1. Создай бота через @BotFather и получи `BOT_TOKEN`.
2. Зарегистрируй магазин в YooKassa, получи `YOOKASSA_SHOP_ID` и `YOOKASSA_SECRET_KEY`.
3. Скопируй `.env.example` в `.env` и заполни значения.
4. Запусти:

```bash
docker compose up --build
```

## Локальный запуск без Docker

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m app.main
```

## Команды бота

- `/start` — запуск воронки
- `/buy` — перейти к оплате
- `/status` — проверить последний платеж
- `/reset` — очистить анкету и начать заново

## Важно

Это MVP. Для продакшена желательно добавить:
- webhook от YooKassa вместо polling-проверки;
- полноценную фискализацию чеков, если нужна по твоей схеме;
- админку;
- лимиты/антиспам;
- логирование и резервные копии БД.
