from datetime import datetime
from unittest.mock import MagicMock, patch

from src.load import run_load
from src.quality import run_validation
from src.transform import transform


class TestPipelineIntegration:
    """Интеграционный тест связки transform -> quality -> load."""

    def test_transform_quality_load(self, sample_payload, sample_df):
        """Данные проходят трансформацию, качество и загрузку."""

        df = transform(sample_payload, datetime(2026, 12, 9, 6, 5))

        assert len(df) == len(sample_payload["rates"])

        with patch("src.quality.gx.get_context") as mock_get_context:
            mock_result = MagicMock()
            mock_result.success = True
            mock_result.statistics = {
                "evaluated_expectations": 5
            }

            mock_validator = MagicMock()
            mock_validator.validate.return_value = mock_result

            mock_context = MagicMock()
            mock_context.get_validator.return_value = mock_validator

            mock_get_context.return_value = mock_context

            run_validation(df)

        with patch("src.load.psycopg2.connect") as mock_connect, \
                patch("src.load.execute_values"):

            mock_conn = MagicMock()
            mock_cursor = MagicMock()

            mock_connect.return_value.__enter__.return_value = mock_conn
            mock_conn.cursor.return_value.__enter__.return_value = mock_cursor

            loaded = run_load(df)

            assert loaded == len(df)