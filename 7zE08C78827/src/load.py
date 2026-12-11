import logging

import pandas as pd
import psycopg2
from psycopg2.extras import execute_values

from src.config import settings

logger = logging.getLogger(__name__)

UPSERT_SQL = """
    INSERT INTO fact_currency_rates
        (currency_code, base_currency, rate_date, rate, load_timestamp)
    VALUES %s
    ON CONFLICT (currency_code, base_currency, rate_date)
    DO UPDATE SET rate = EXCLUDED.rate,
                  load_timestamp = EXCLUDED.load_timestamp;
"""


def run_load(df: pd.DataFrame) -> int:
    """Идемпотентная загрузка записей в DWH (FR-3.2, NFR-3)."""
    cols = ["currency_code", "base_currency", "rate_date", "rate", "load_timestamp"]
    rows = list(df[cols].itertuples(index=False, name=None))
    with psycopg2.connect(settings.postgres_dsn) as conn:
        with conn.cursor() as cur:
            execute_values(cur, UPSERT_SQL, rows)
    logger.info("Загружено записей в fact_currency_rates: %d", len(rows))
    return len(rows)


def run_load_task(**context) -> int:
    """Задача Airflow: загрузка записей, полученных из XCom."""
    records = context["ti"].xcom_pull(task_ids="transform")
    if not records:
        logger.warning("Нет данных для загрузки")
        return 0
    df = pd.DataFrame(records)
    df["rate_date"] = pd.to_datetime(df["rate_date"]).dt.date
    df["load_timestamp"] = pd.to_datetime(df["load_timestamp"])
    return run_load(df)