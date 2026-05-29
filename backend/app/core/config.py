from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

"""безпечне витягування секретів з .env. Можна буде безпечно витягувати секретні ключі у будь-якому місці коду"""

_env_file = Path(__file__).resolve().parent.parent.parent / ".env"

class Settings(BaseSettings):
    PROJECT_NAME: str = "Nummus API"
    DATABASE_URL: str
    SECRET_KEY: str = "super-secret-key-for-dev"

    model_config = SettingsConfigDict(env_file=str(_env_file), extra="ignore")

settings = Settings()