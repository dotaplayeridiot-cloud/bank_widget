"""Конвертация RUB/USD/EUR без сетевых запросов и настоящих ключей."""

import os
from collections.abc import Iterator
from copy import deepcopy
from typing import Any
from unittest.mock import Mock, patch

import pytest
import requests

from src.external_api import API_URL, ENV_PATH, convert_to_rub


@pytest.fixture
def transaction() -> dict[str, Any]:
    """Транзакция с вложенной структурой из operations.json."""
    return {"operationAmount": {"amount": "10.50", "currency": {"code": "USD"}}}


@pytest.fixture(autouse=True)
def api_environment() -> Iterator[Mock]:
    """Изолировать тесты от .env, настоящего ключа и сети."""
    with (
        patch("src.external_api.load_dotenv"),
        patch.dict(os.environ, {"EXCHANGE_RATES_API_KEY": "test-key"}),
        patch("src.external_api.requests.get") as get,
    ):
        get.return_value = Mock()
        yield get


@pytest.mark.parametrize("amount", ["10.50", "0", 123, -5.5])
def test_rub_without_network(transaction: dict[str, Any], api_environment: Mock, amount: str | float) -> None:
    """Рубли возвращаются как float без запроса и без API-ключа."""
    transaction["operationAmount"] = {"amount": amount, "currency": {"code": "RUB"}}
    with patch.dict(os.environ, {}, clear=True):
        result = convert_to_rub(transaction)
    assert result == float(amount)
    assert isinstance(result, float)
    api_environment.assert_not_called()


@pytest.mark.parametrize("currency", ["USD", "EUR"])
def test_convert_foreign_currency(transaction: dict[str, Any], api_environment: Mock, currency: str) -> None:
    """Запрос передаёт валюту, сумму, ключ и таймаут; вход не меняется."""
    transaction["operationAmount"]["currency"]["code"] = currency
    original = deepcopy(transaction)
    api_environment.return_value.json.return_value = {"success": True, "result": 987.65}
    with patch("src.external_api.load_dotenv") as dotenv:
        assert convert_to_rub(transaction) == 987.65
    dotenv.assert_called_once_with(ENV_PATH)
    api_environment.assert_called_once_with(
        API_URL,
        headers={"apikey": "test-key"},
        params={"from": currency, "to": "RUB", "amount": 10.5},
        timeout=10,
    )
    api_environment.return_value.raise_for_status.assert_called_once_with()
    assert transaction == original


@pytest.mark.parametrize("result", [0, 100])
def test_integer_api_result_is_float(transaction: dict[str, Any], api_environment: Mock, result: int) -> None:
    """Нулевой и целый результат API тоже возвращается как float."""
    api_environment.return_value.json.return_value = {"success": True, "result": result}
    value = convert_to_rub(transaction)
    assert value == float(result)
    assert isinstance(value, float)


def test_missing_key(transaction: dict[str, Any], api_environment: Mock) -> None:
    """Без ключа запрос не отправляется."""
    with patch.dict(os.environ, {}, clear=True), pytest.raises(RuntimeError, match="EXCHANGE_RATES_API_KEY"):
        convert_to_rub(transaction)
    api_environment.assert_not_called()


def test_key_loaded_from_env_file(transaction: dict[str, Any], api_environment: Mock) -> None:
    """Ключ читается после загрузки .env."""
    api_environment.return_value.json.return_value = {"success": True, "result": 100.0}
    with (
        patch.dict(os.environ, {}, clear=True),
        patch(
            "src.external_api.load_dotenv",
            side_effect=lambda _: os.environ.update({"EXCHANGE_RATES_API_KEY": "file-test-key"}),
        ),
    ):
        assert convert_to_rub(transaction) == 100.0
    assert api_environment.call_args.kwargs["headers"] == {"apikey": "file-test-key"}


def test_unsupported_currency(transaction: dict[str, Any], api_environment: Mock) -> None:
    """Неизвестная валюта не маскируется под рубли."""
    transaction["operationAmount"]["currency"]["code"] = "GBP"
    with pytest.raises(ValueError, match="валюта"):
        convert_to_rub(transaction)
    api_environment.assert_not_called()


@pytest.mark.parametrize("amount", ["NaN", "inf", "-inf", "not a number"])
def test_invalid_amount(transaction: dict[str, Any], api_environment: Mock, amount: str) -> None:
    """Нечисловая или бесконечная сумма не отправляется API."""
    transaction["operationAmount"]["amount"] = amount
    with pytest.raises(ValueError):
        convert_to_rub(transaction)
    api_environment.assert_not_called()


@pytest.mark.parametrize("error", [requests.Timeout("timeout"), requests.ConnectionError("offline")])
def test_network_errors(transaction: dict[str, Any], api_environment: Mock, error: Exception) -> None:
    """Сетевые ошибки передаются вызывающему коду."""
    api_environment.side_effect = error
    with pytest.raises(type(error)):
        convert_to_rub(transaction)


def test_http_error(transaction: dict[str, Any], api_environment: Mock) -> None:
    """JSON не разбирается после ошибки HTTP."""
    api_environment.return_value.raise_for_status.side_effect = requests.HTTPError("401")
    with pytest.raises(requests.HTTPError):
        convert_to_rub(transaction)
    api_environment.return_value.json.assert_not_called()


@pytest.mark.parametrize(
    "payload",
    [
        None,
        [],
        {},
        {"success": False},
        {"success": True},
        {"success": True, "result": None},
        {"success": True, "result": "123"},
        {"success": True, "result": True},
        {"success": True, "result": float("nan")},
        {"success": True, "result": float("inf")},
    ],
)
def test_invalid_api_response(transaction: dict[str, Any], api_environment: Mock, payload: Any) -> None:
    """Невалидный ответ API не превращается в успешную сумму."""
    api_environment.return_value.json.return_value = payload
    with pytest.raises(ValueError):
        convert_to_rub(transaction)


def test_api_invalid_json(transaction: dict[str, Any], api_environment: Mock) -> None:
    """Ошибка разбора JSON от сервиса остаётся видимой."""
    api_environment.return_value.json.side_effect = requests.exceptions.JSONDecodeError("invalid", "<html>", 0)
    with pytest.raises(ValueError):
        convert_to_rub(transaction)
