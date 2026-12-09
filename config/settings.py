from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    """All the app's settings, read from the.env file"""
    app_name: str = "Ripped Lions API"
    debug: bool = False
    database_url: str = "sqlite:///./dev.db"
    reg_fee: int = 2000

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
settings = Settings()