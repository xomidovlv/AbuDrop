import os
from dataclasses import dataclass


def _bool(name: str, default: bool) -> bool:
    return os.getenv(name, str(default)).strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    # --- existing ---
    database_url: str = os.getenv("DATABASE_URL", "postgresql+psycopg://abudrop:abudrop@localhost:5432/abudrop")
    redis_url: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    cors_origins: tuple[str, ...] = tuple(
        o.strip() for o in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",") if o.strip()
    )
    bymykel_base_url: str = os.getenv(
        "BYMYKEL_BASE_URL", "https://raw.githubusercontent.com/ByMykel/CSGO-API/main/public/api"
    )
    bymykel_language: str = os.getenv("BYMYKEL_LANGUAGE", "en")
    catalog_cache_dir: str = os.getenv("CATALOG_CACHE_DIR", "./.cache/catalog")
    allow_demo_data: bool = _bool("ALLOW_DEMO_DATA", True)
    default_page_size: int = int(os.getenv("DEFAULT_PAGE_SIZE", "24"))
    max_page_size: int = 100

    # --- auth / app ---
    app_env: str = os.getenv("APP_ENV", "development")
    session_secret: str = os.getenv("SESSION_SECRET", "")
    session_ttl_seconds: int = int(os.getenv("SESSION_TTL_SECONDS", str(7 * 24 * 3600)))
    telegram_bot_token: str = os.getenv("TELEGRAM_BOT_TOKEN", os.getenv("BOT_TOKEN", ""))
    telegram_init_data_max_age: int = int(os.getenv("TELEGRAM_INIT_DATA_MAX_AGE", "86400"))
    dev_mock_auth: bool = _bool("DEV_MOCK_AUTH", False)

    # --- Steam ---
    public_base_url: str = os.getenv("PUBLIC_BASE_URL", "http://localhost:8000")
    frontend_url: str = os.getenv("FRONTEND_URL", "http://localhost:5173")
    steam_api_key: str = os.getenv("STEAM_API_KEY", "")
    inventory_cache_ttl: int = int(os.getenv("INVENTORY_CACHE_TTL", "300"))
    inventory_refresh_cooldown: int = int(os.getenv("INVENTORY_REFRESH_COOLDOWN", "60"))
    trade_url_encryption_key: str = os.getenv("TRADE_URL_ENCRYPTION_KEY", "")


settings = Settings()
