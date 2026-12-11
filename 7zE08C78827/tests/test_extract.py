import pytest
from unittest.mock import MagicMock, patch

from src.extract import fetch_rates, save_raw


class TestFetchRates:
    """Тесты функции запроса курсов у API."""

    @patch("src.extract.requests.get")
    def test_success_response(self, mock_get):
        """Штатный ответ: код 200, result=success."""

        mock_get.return_value = MagicMock(status_code=200)
        mock_get.return_value.json.return_value = {
            "result": "success",
            "base_code": "USD",
            "rates": {
                "RUB": 91.5,
                "EUR": 0.92,
            },
            "time_last_update_utc": "Tue, 09 Dec 2026 06:00:01 +0000",
        }

        payload = fetch_rates("USD")

        assert payload["result"] == "success"
        assert payload["rates"]["RUB"] == 91.5

    @patch("src.extract.requests.get")
    def test_http_429_raises(self, mock_get):
        """Код 429 вызывает ConnectionError для повтора."""

        mock_get.return_value = MagicMock(status_code=429)

        with pytest.raises(ConnectionError, match="429"):
            fetch_rates("USD")

    @patch("src.extract.requests.get")
    def test_api_error_result(self, mock_get):
        """Поле result != success вызывает ValueError."""

        mock_get.return_value = MagicMock(status_code=200)
        mock_get.return_value.json.return_value = {
            "result": "error",
            "error-type": "invalid-base",
        }

        with pytest.raises(ValueError, match="invalid-base"):
            fetch_rates("XXX")


class TestSaveRaw:
    """Тесты сохранения сырого ответа в MinIO."""

    @patch("src.extract.boto3.client")
    def test_save_raw_returns_key(self, mock_boto_client):
        """Проверяется формирование ключа объекта."""

        payload = {
            "result": "success",
            "base_code": "USD",
            "rates": {
                "RUB": 91.5
            },
            "time_last_update_utc": "Tue, 09 Dec 2026 06:00:01 +0000",
        }

        mock_s3 = MagicMock()
        mock_boto_client.return_value = mock_s3

        key = save_raw(payload, "USD")

        assert key == "rates/2026-12-09/USD.json"
        mock_s3.put_object.assert_called_once()