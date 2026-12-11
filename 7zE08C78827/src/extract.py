import json
import logging
from datetime import datetime

import boto3
import requests

from src.config import settings


logger = logging.getLogger(__name__)


def fetch_rates(base_currency: str) -> dict:
    """Запрашивает текущие курсы у API и проверяет успешность ответа."""

    url = f"{settings.api_url}{base_currency}"
    response = requests.get(url, timeout=30)

    if response.status_code == 429:
        raise ConnectionError("HTTP 429: превышен лимит запросов API")

    response.raise_for_status()
    payload = response.json()

    if payload.get("result") != "success":
        raise ValueError(f"Ошибка API: {payload.get('error-type')}")

    logger.info("Получен ответ от API для базовой валюты %s", base_currency)
    return payload


def save_raw(payload: dict, base_currency: str) -> str:
    """Сохраняет сырой ответ в MinIO без изменений."""

    rate_date = datetime.strptime(
        payload["time_last_update_utc"],
        "%a, %d %b %Y %H:%M:%S %z",
    ).date()

    key = f"rates/{rate_date.isoformat()}/{base_currency}.json"

    s3 = boto3.client(
        "s3",
        endpoint_url=settings.minio_endpoint,
        aws_access_key_id=settings.minio_access_key,
        aws_secret_access_key=settings.minio_secret_key,
    )

    s3.put_object(
        Bucket=settings.minio_bucket_raw,
        Key=key,
        Body=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
    )

    logger.info(
        "Сырой ответ сохранён: s3://%s/%s",
        settings.minio_bucket_raw,
        key,
    )

    return key


def run_extract() -> str:
    """Точка входа задачи Airflow; возвращает ключ объекта в MinIO."""

    payload = fetch_rates(settings.base_currency)
    return save_raw(payload, settings.base_currency)