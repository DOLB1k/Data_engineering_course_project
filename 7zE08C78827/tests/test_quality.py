from unittest.mock import MagicMock, patch

from src.quality import run_validation


class TestQuality:
    """Тесты модуля контроля качества."""

    @patch("src.quality.gx.get_context")
    def test_run_validation_success(self, mock_get_context, sample_df):
        """Успешное прохождение проверок качества."""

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

        run_validation(sample_df)

        mock_validator.validate.assert_called_once()