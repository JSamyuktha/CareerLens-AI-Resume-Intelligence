from functools import lru_cache
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.0-flash"
    qdrant_url: str = "http://localhost:6333"
    qdrant_api_key: str = ""
    database_url: str = "sqlite:///./careerlens.db"
    api_host: str = "127.0.0.1"
    api_port: int = 8000
    max_upload_mb: int = 10
    log_level: str = "INFO"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

@lru_cache
def get_settings() -> Settings:
    return Settings()
