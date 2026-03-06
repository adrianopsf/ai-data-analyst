"""Application configuration loaded from environment variables."""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Central configuration for the AI Data Analyst application."""

    # Database
    database_url: str = "postgresql://analyst:analyst@localhost:5432/crm_analytics"

    # LLM
    llm_provider: str = "openai"
    llm_model: str = "gpt-4o-mini"
    llm_api_key: str = ""
    llm_base_url: str = ""

    # App
    app_env: str = "development"
    log_level: str = "INFO"

    # SQL Safety
    sql_query_timeout: int = 30
    sql_max_rows: int = 10000

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8", "extra": "ignore"}


settings = Settings()
