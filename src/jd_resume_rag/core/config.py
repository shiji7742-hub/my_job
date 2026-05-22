from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="APP_", extra="ignore")

    database_url: str = "sqlite:///./data/app.db"


def get_settings() -> Settings:
    return Settings()
