from pathlib import Path

from pydantic_settings import BaseSettings

BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    database_url: str = "changeme"
    secret_key: str = "changeme"
    debug: bool = False
    telegram_bot_token: str = "changeme"
    telegram_bot_username: str = "changeme"

    redis_host: str = "changeme"
    redis_port: int = 6379

    celery_broker_url: str = "changeme"
    celery_result_backend: str = "changeme"

    model_config = {"env_file": BASE_DIR / ".env", "env_file_encoding": "utf-8"}


settings = Settings()
