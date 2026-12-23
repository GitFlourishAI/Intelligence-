from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "Equity Catalyst Intelligence"
    database_url: str = "sqlite:///./catalyst_intelligence.db"
    llm_provider: str = ""
    llm_api_key: str = ""
    llm_base_url: str = ""
    llm_model: str = ""
    request_timeout_seconds: int = 15
    max_source_chars: int = 50000
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()

def ai_configured() -> bool:
    return bool(settings.llm_api_key and settings.llm_base_url and settings.llm_model)
