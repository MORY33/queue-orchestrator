from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql+asyncpg://pagaya:pagaya@localhost:5432/queue_manager"
    DATABASE_URL_SYNC: str = "postgresql://pagaya:pagaya@localhost:5432/queue_manager"
    REDIS_URL: str = "redis://localhost:6379/0"
    CELERY_BROKER_URL: str = "redis://localhost:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/1"

    model_config = {"env_file": ".env"}


settings = Settings()
