from datetime import date, datetime

import pandas as pd
import pytest


@pytest.fixture
def sample_payload() -> dict:
    """Типовой ответ API."""

    return {
        "result": "success",
        "base_code": "USD",
        "rates": {
            "RUB": 91.5,
            "EUR": 0.92,
            "GBP": 0.79,
        },
        "time_last_update_utc": "Tue, 09 Dec 2026 06:00:01 +0000",
    }


@pytest.fixture
def sample_df() -> pd.DataFrame:
    """Типовой DataFrame после трансформации."""

    return pd.DataFrame(
        [
            {
                "currency_code": "RUB",
                "base_currency": "USD",
                "rate_date": date(2026, 12, 9),
                "rate": 91.5,
                "load_timestamp": datetime(2026, 12, 9, 6, 5, 0),
            },
            {
                "currency_code": "EUR",
                "base_currency": "USD",
                "rate_date": date(2026, 12, 9),
                "rate": 0.92,
                "load_timestamp": datetime(2026, 12, 9, 6, 5, 0),
            },
            {
                "currency_code": "GBP",
                "base_currency": "USD",
                "rate_date": date(2026, 12, 9),
                "rate": 0.79,
                "load_timestamp": datetime(2026, 12, 9, 6, 5, 0),
            },
        ]
    )