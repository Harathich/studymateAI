from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent

class Settings(BaseSettings):
    APP_NAME: str = "StudyMate AI"
    APP_VERSION: str = "1.0.0"

    DEBUG: bool = True

    MAX_FILE_SIZE: int = Field(
        default= 10 * 1024 * 1024,
        gt = 0
    )

    GEMINI_API_KEY: str

    model_config = SettingsConfigDict(
        env_file = (BASE_DIR/".env", ".env"),
        env_file_encoding = "utf-8",
        extra = "ignore")

settings = Settings()
    