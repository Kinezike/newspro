"""Application configuration using Pydantic Settings."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables and .env file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/sectorpulse"

    # External API Keys
    NEODATA_API_KEY: str = ""
    DEEPSEEK_API_KEY: str = ""

    # WeChat Work (Enterprise WeChat) notification
    WECHAT_CORP_ID: str = ""
    WECHAT_AGENT_ID: str = ""
    WECHAT_SECRET: str = ""

    # Signal scoring weights (must sum to 1.0)
    SIGNAL_POLICY_WEIGHT: float = 0.3
    SIGNAL_FUND_WEIGHT: float = 0.4
    SIGNAL_TECH_WEIGHT: float = 0.3

    # CORS
    CORS_ORIGINS: str = "http://localhost:3000,http://localhost:5173"

    # Application
    APP_NAME: str = "SectorPulse"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = False


# Global settings singleton
settings = Settings()
