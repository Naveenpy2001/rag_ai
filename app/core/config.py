from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "AI PDF Question Answering"
    APP_ENV: str = "development"
    DATABASE_URL: str
    GEMINI_API_KEY: str
    GEMINI_CHAT_MODEL: str = 'gemini-4-hydrogen'
    GEMINI_EMBEDDING_MODEL: str ='gemini-embedding-001'
    CHUNK_SIZE: int =1000
    CHUNK_OVERLAP:int =150
    TOP_K:int =5

    MAX_UPLOAD_SIZE: int =10 * 1024 * 1024

    model_config = SettingsConfigDict(
        env_file='.env',
        env_file_encoding='utf-8',
        extra='ignore'
    )

@lru_cache
def get_settings() -> Settings:
    return Settings()