from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    BOT_TOKEN: str
    ADMIN_IDS: str = ""

    DATABASE_URL: str

    YOOKASSA_SHOP_ID: str
    YOOKASSA_SECRET_KEY: str
    YOOKASSA_RETURN_URL: str = "https://t.me/your_bot"
    PRICE_RUB: str = "990.00"

    OPENAI_API_KEY: str | None = None
    OPENAI_MODEL: str = "gpt-4.1-mini"

    WEBHOOK_BASE_URL: str | None = None

    class Config:
        env_file = ".env"


settings = Settings()


def admin_ids() -> list[int]:
    ids = []
    for raw in settings.ADMIN_IDS.split(","):
        raw = raw.strip()
        if raw.isdigit():
            ids.append(int(raw))
    return ids
