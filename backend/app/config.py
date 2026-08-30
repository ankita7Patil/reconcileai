from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "development"
    database_url: str = "sqlite:///./reconcileai.db"
    frontend_origin: str = "http://localhost:5173"
    auto_reconcile_threshold: float = 0.90
    review_recommended_threshold: float = 0.70
    llm_provider: str = "none"
    gemini_api_key: str = ""
    openai_api_key: str = ""
    # Razorpay live credentials
    razorpay_key_id: str = ""
    razorpay_key_secret: str = ""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
