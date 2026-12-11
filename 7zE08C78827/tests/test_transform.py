from datetime import datetime

from src.transform import transform


class TestTransform:
    """Тесты модуля трансформации."""

    def test_shape_and_columns(self, sample_payload):
        """Результат: 3 строки и 5 столбцов."""

        df = transform(sample_payload, datetime(2026, 12, 9, 6, 5))

        assert len(df) == 3

        assert list(df.columns) == [
            "currency_code",
            "base_currency",
            "rate_date",
            "rate",
            "load_timestamp",
        ]

    def test_rate_types(self, sample_payload):
        """Курс — числовой тип, дата — тип date."""

        df = transform(sample_payload, datetime(2026, 12, 9, 6, 5))

        assert df["rate"].dtype == "float64"
        assert df["rate_date"].iloc[0].isoformat() == "2026-12-09"

    def test_invalid_rate_dropped(self, sample_payload):
        """Запись с нечисловым курсом отбрасывается."""

        sample_payload["rates"]["BAD"] = "not_a_number"

        df = transform(sample_payload, datetime(2026, 12, 9, 6, 5))

        assert "BAD" not in df["currency_code"].values
        assert len(df) == 3

    def test_deduplication_does_not_break_data(self, sample_payload):
        """Дедупликация не удаляет корректные записи."""

        df = transform(sample_payload, datetime(2026, 12, 9, 6, 5))

        assert len(df) == len(sample_payload["rates"])