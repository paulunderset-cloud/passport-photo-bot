"""Application settings loaded from environment variables."""
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application configuration via environment variables."""
    
    # Telegram Bot Tokens
    ru_bot_token: str = ""
    global_bot_token: str = ""
    
    # AI Services
    removebg_api_key: str = ""
    photoroom_api_key: str = ""
    
    # API
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    secret_key: str = "change-me-in-production"
    
    # Business
    stars_price_ru: int = 100
    stars_price_global: int = 150
    free_previews: int = 1
    
    # Storage
    storage_dir: str = "./data"
    max_file_age_hours: int = 24
    max_processing_seconds: int = 60
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        env_prefix = ""
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()