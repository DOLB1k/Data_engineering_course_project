from unittest.mock import MagicMock, patch

from src.load import run_load


class TestLoad:
    """Тесты модуля загрузки."""

    def test_run_load_calls_upsert(self, sample_df):
        """Загрузка вызывает пакетную вставку."""

        with patch("src.load.psycopg2.connect") as mock_connect, \
                patch("src.load.execute_values") as mock_execute_values:

            mock_conn = MagicMock()
            mock_cursor = MagicMock()

            mock_connect.return_value.__enter__.return_value = mock_conn
            mock_conn.cursor.return_value.__enter__.return_value = mock_cursor

            result = run_load(sample_df)

            assert result == len(sample_df)
            mock_execute_values.assert_called_once()