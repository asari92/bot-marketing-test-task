from dataclasses import dataclass
import os

@dataclass(frozen=True)
class Settings:
    pg_host: str
    pg_port: int
    pg_db: str
    pg_user: str
    pg_password: str
    interval_minutes: int
    request_timeout_seconds: int
    base_currency: str
    symbols: str

def get_settings() -> Settings:
    return Settings(
        pg_host=os.getenv("POSTGRES_HOST", "db"),
        pg_port=int(os.getenv("POSTGRES_PORT", "5432")),
        pg_db=os.getenv("POSTGRES_DB", "app"),
        pg_user=os.getenv("POSTGRES_USER", "app"),
        pg_password=os.getenv("POSTGRES_PASSWORD", "app"),
        interval_minutes=int(os.getenv("INTERVAL_MINUTES", "5")),
        request_timeout_seconds=int(os.getenv("REQUEST_TIMEOUT_SECONDS", "10")),
        base_currency=os.getenv("BASE_CURRENCY", "USD"),
        symbols=os.getenv("SYMBOLS", "EUR,RUB,KZT"),
    )
