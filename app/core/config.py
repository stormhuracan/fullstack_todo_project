from pydantic import BaseSettings

class Settings(BaseSettings): # type: ignore
    database_url: str
    secret_key: str
    debug: bool = False

    # Новый синтаксис для Pydantic 2
    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8"
    }

# Создаём объект настроек
settings = Settings()
