import json
import logging
from datetime import datetime, timezone

import boto3
import pandas as pd

from src.config import settings


logger = logging.getLogger(__name__)

KEY = ["currency_code", "base_currency", "rate_date"]


def transform(payload: dict, load_ts: datetime) -> pd.DataFrame:
    """Преобразует JSON-ответ API в плоскую таблицу фактов."""

    df = (
        pd.Series(payload["rates"], name="rate")
        .rename_axis("currency_code")
        .reset_index()
    )

    df["base_currency"] = payload["base_code"]
    df["rate_date"] = pd.to_datetime(payload["time_last_update_utc"]).date()

    df["rate"] = pd.to_numeric(df["rate"], errors="coerce")

    dropped = int(df["rate"].isna().sum())
    if dropped:
        logger.warning("Отброшено записей без корректного курса: %d", dropped)

    df = df.dropna(subset=["rate"])

    df["load_timestamp"] = load_ts
    df = df.drop_duplicates(subset=KEY)

    logger.info("Подготовлено записей: %d", len(df))

    return df[["currency_code", "base_currency", "rate_date", "rate", "load_timestamp"]]


def run_transform_task(**context) -> list[dict]:
    """Задача Airflow для трансформации данных."""

    ti = context["ti"]
    key = _resolve_key(context)

    if not key:
        raise ValueError("Не получен ключ сырого объекта из задачи extract")

    s3 = boto3.client(
        "s3",
        endpoint_url=settings.minio_endpoint,
        aws_access_key_id=settings.minio_access_key,
        aws_secret_access_key=settings.minio_secret_key,
    )

    obj = s3.get_object(
        Bucket=settings.minio_bucket_raw,
        Key=key,
    )

    payload = json.loads(obj["Body"].read().decode("utf-8"))

    load_ts = datetime.now(timezone.utc).replace(tzinfo=None)
    df = transform(payload, load_ts)

    out = df.copy()
    out["rate_date"] = out["rate_date"].astype(str)
    out["load_timestamp"] = out["load_timestamp"].astype(str)

    return out.to_dict("records")

def _resolve_key(context) -> str:
    """Ключ из XCom, а при его отсутствии - последний сырой объект в MinIO."""
    key = context["ti"].xcom_pull(task_ids="extract")
    if key:
        return key

    import boto3
    s3 = boto3.client(
        "s3",
        endpoint_url=settings.minio_endpoint,
        aws_access_key_id=settings.minio_access_key,
        aws_secret_access_key=settings.minio_secret_key,
        region_name="us-east-1",
    )
    resp = s3.list_objects_v2(Bucket=settings.minio_bucket_raw, Prefix="rates/")
    contents = resp.get("Contents") or []
    if not contents:
        raise ValueError("В сыром слое нет ни одного объекта")
    latest = max(contents, key=lambda o: o["LastModified"])["Key"]
    logger.warning("XCom пуст, использую последний сырой объект: %s", latest)
    return latest