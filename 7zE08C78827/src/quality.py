import json
import logging
from pathlib import Path

import pandas as pd

logger = logging.getLogger(__name__)

SUITE_PATH = (
    Path(__file__).resolve().parents[1]
    / "gx" / "expectations" / "currency_rates_suite.json"
)
SUITE_NAME = "currency_rates_suite"
EXPECTED_COLS = [
    "currency_code", "base_currency", "rate_date", "rate", "load_timestamp",
]


def _to_df(records: list) -> pd.DataFrame:
    df = pd.DataFrame(records)
    df["rate_date"] = pd.to_datetime(df["rate_date"]).dt.date
    df["load_timestamp"] = pd.to_datetime(df["load_timestamp"])
    return df[EXPECTED_COLS]


def _bounds():
    suite = json.loads(SUITE_PATH.read_text(encoding="utf-8"))
    for exp in suite["expectations"]:
        if exp["expectation_type"] == "expect_column_values_to_be_between":
            return exp["kwargs"]["min_value"], exp["kwargs"]["max_value"]
    return 0.000001, 100_000_000


def _pandas_checks(df: pd.DataFrame, lo: float, hi: float) -> list:
    errors = []
    if df["currency_code"].isna().any():
        errors.append("currency_code содержит пропуски")
    if df["rate"].isna().any():
        errors.append("rate содержит пропуски")
    if df["currency_code"].duplicated().any():
        errors.append("дубликаты currency_code в одном ответе")
    bad = df.loc[~df["rate"].between(lo, hi), "currency_code"]
    if len(bad):
        errors.append(f"курс вне диапазона [{lo}, {hi}]: {sorted(bad.unique())[:10]}")
    if list(df.columns) != EXPECTED_COLS:
        errors.append(f"неожиданная структура таблицы: {list(df.columns)}")
    return errors


def _validate_with_gx(df: pd.DataFrame) -> None:
    import great_expectations as gx
    from great_expectations.core.expectation_configuration import (
        ExpectationConfiguration,
    )

    suite_json = json.loads(SUITE_PATH.read_text(encoding="utf-8"))
    context = gx.get_context(mode="ephemeral")
    datasource = context.sources.add_pandas(name="pandas")
    asset = datasource.add_dataframe_asset(name="currency_rates")
    batch_request = asset.build_batch_request(dataframe=df)

    suite = context.add_expectation_suite(expectation_suite_name=SUITE_NAME)
    for exp in suite_json["expectations"]:
        suite.add_expectation(
            ExpectationConfiguration(
                expectation_type=exp["expectation_type"],
                kwargs=exp["kwargs"],
            )
        )

    validator = context.get_validator(batch_request=batch_request, expectation_suite=suite)
    result = validator.validate()

    if not result.success:
        failed = [
            r.expectation_config.expectation_type
            for r in result.results if not r.success
        ]
        raise ValueError(f"Контроль качества не пройден: {failed}")

    logger.info("Контроль качества пройден (Great Expectations): %d проверок",
                len(result.results))


def run_validation(df: pd.DataFrame) -> None:
    """FR-5.1 - FR-5.3: основная ветка GX, резервная - pandas с диагностикой."""
    lo, hi = _bounds()
    try:
        _validate_with_gx(df)
    except ValueError:
        raise
    except Exception as exc:
        logger.warning("Great Expectations недоступен (%s), резервные проверки", exc)
        errors = _pandas_checks(df, lo, hi)
        if errors:
            logger.error("Проверки не пройдены: %s", errors)
            raise ValueError(f"Контроль качества не пройден: {errors}")
        logger.info("Контроль качества пройден (резервные проверки): 5 проверок")


def run_quality_task(**context) -> bool:
    records = context["ti"].xcom_pull(task_ids="transform")
    if not records:
        raise ValueError("Нет данных из задачи transform")
    run_validation(_to_df(records))
    return True