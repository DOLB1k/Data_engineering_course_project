import os

from dataclasses import dataclass
from dotenv import load_dotenv


load_dotenv()


def _get_postgres_dsn() -> str:
    return os.getenv(
        "POSTGRES_DSN",
        (
            f"postgresql://{os.getenv('POSTGRES_USER', 'etl_user')}:"
            f"{os.getenv('POSTGRES_PASSWORD', 'etl_password')}@"
            f"{os.getenv('POSTGRES_HOST', 'postgres')}:"
            f"{os.getenv('POSTGRES_PORT', '5432')}/"
            f"{os.getenv('POSTGRES_DB', 'currency_dwh')}"
        ),
    )


@dataclass(frozen=True)
class Settings:
    base_currency: str = os.getenv("BASE_CURRENCY", "USD")
    api_url: str = os.getenv("API_URL", "https://open.er-api.com/v6/latest/")

    minio_endpoint: str = os.getenv("MINIO_ENDPOINT", "http://localhost:9000")
    minio_access_key: str = os.getenv("MINIO_ACCESS_KEY", "minioadmin")
    minio_secret_key: str = os.getenv("MINIO_SECRET_KEY", "minioadmin")
    minio_bucket_raw: str = os.getenv("MINIO_BUCKET_RAW", "currency-raw")

    postgres_dsn: str = _get_postgres_dsn()


settings = Settings()