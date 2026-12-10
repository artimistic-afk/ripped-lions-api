from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

class Settings(BaseSettings):
    """All the app's settings, read from the.env file"""
    app_name: str = "Ripped Lions API"
    debug: bool = False
    database_url: str = "sqlite:///./dev.db"
    reg_fee: int = 2000
    groq_api_key: str = ""
    groq_model: str = "llama-3.3-70b-versatile"
    ai_database_url: str = ""
    secret_key: str = Field(min_length=32)  # no default: must be in .env
    token_minutes: int = 480

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
settings = Settings()