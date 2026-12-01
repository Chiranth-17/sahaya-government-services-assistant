from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="SAHAYA_", env_file=ROOT / ".env", extra="ignore")
    database_url: str = f"sqlite:///{ROOT / 'backend/runtime/sahaya.db'}"
    cors_origins: list[str] = ["http://localhost:5178", "http://127.0.0.1:5178"]
    encryption_key: str = ""
    llm_provider: str = "grounded-local"
    llm_api_key: str = ""
    llm_base_url: str = "https://api.openai.com/v1"
    llm_model: str = ""
    rate_limit: int = 180
    session_hours: int = 24


settings = Settings()
