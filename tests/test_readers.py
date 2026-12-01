"""Чтение CSV- и XLSX-файлов: Mock/patch для pandas и проверка реальных файлов."""

from pathlib import Path
from typing import Any
from unittest.mock import Mock, patch

import pytest

from src.readers import read_csv_transactions, read_excel_transactions

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
CSV_PATH = DATA_DIR / "transactions.csv"
EXCEL_PATH = DATA_DIR / "transactions_excel.xlsx"

TRANSACTIONS: list[dict[str, Any]] = [
    {
        "id": 441945886,
        "state": "EXECUTED",
        "date": "2019-08-26T10:50:58.294041",
        "amount": 31957.58,
        "currency_name": "руб.",
        "currency_code": "RUB",
        "from": "Maestro 1596837868705199",
        "to": "Счет 64686473678894779589",
        "description": "Перевод организации",
    }
]


@patch("src.readers.pd.read_csv")
def test_read_csv_transactions(mock_read_csv: Mock) -> None:
    """CSV читается через pandas.read_csv, результат — список словарей."""
    data_frame = Mock()
    data_frame.to_dict.return_value = TRANSACTIONS
    mock_read_csv.return_value = data_frame

    result = read_csv_transactions("data/transactions.csv")

    assert result == TRANSACTIONS
    mock_read_csv.assert_called_once_with("data/transactions.csv")
    data_frame.to_dict.assert_called_once_with(orient="records")


@patch("src.readers.pd.read_excel")
def test_read_excel_transactions(mock_read_excel: Mock) -> None:
    """XLSX читается через pandas.read_excel, результат — список словарей."""
    data_frame = Mock()
    data_frame.to_dict.return_value = TRANSACTIONS
    mock_read_excel.return_value = data_frame

    result = read_excel_transactions("data/transactions_excel.xlsx")

    assert result == TRANSACTIONS
    mock_read_excel.assert_called_once_with("data/transactions_excel.xlsx")
    data_frame.to_dict.assert_called_once_with(orient="records")


@pytest.mark.parametrize("file_path", ["data/transactions.csv", Path("data/transactions.csv")])
@patch("src.readers.pd.read_csv")
def test_read_csv_accepts_str_and_path(mock_read_csv: Mock, file_path: str | Path) -> None:
    """Аргументом может быть строка или Path: путь передаётся в pandas без изменений."""
    mock_read_csv.return_value.to_dict.return_value = TRANSACTIONS

    assert read_csv_transactions(file_path) == TRANSACTIONS
    mock_read_csv.assert_called_once_with(file_path)


@pytest.mark.parametrize("file_path", ["data/transactions_excel.xlsx", Path("data/transactions_excel.xlsx")])
@patch("src.readers.pd.read_excel")
def test_read_excel_accepts_str_and_path(mock_read_excel: Mock, file_path: str | Path) -> None:
    """Аргументом может быть строка или Path: путь передаётся в pandas без изменений."""
    mock_read_excel.return_value.to_dict.return_value = TRANSACTIONS

    assert read_excel_transactions(file_path) == TRANSACTIONS
    mock_read_excel.assert_called_once_with(file_path)


@patch("src.readers.pd.read_csv", side_effect=FileNotFoundError)
def test_read_csv_error_propagates(mock_read_csv: Mock) -> None:
    """Ошибка чтения CSV не скрывается и передаётся вызывающему коду."""
    with pytest.raises(FileNotFoundError):
        read_csv_transactions("data/missing.csv")
    mock_read_csv.assert_called_once_with("data/missing.csv")


@patch("src.readers.pd.read_excel", side_effect=FileNotFoundError)
def test_read_excel_error_propagates(mock_read_excel: Mock) -> None:
    """Ошибка чтения XLSX не скрывается и передаётся вызывающему коду."""
    with pytest.raises(FileNotFoundError):
        read_excel_transactions("data/missing.xlsx")
    mock_read_excel.assert_called_once_with("data/missing.xlsx")


def test_read_csv_real_file() -> None:
    """Настоящий CSV из data/ читается в непустой список словарей с нужными полями."""
    transactions = read_csv_transactions(CSV_PATH)

    assert transactions
    assert {"id", "state", "date", "amount", "currency_code", "description"} <= set(transactions[0])


def test_read_excel_real_file() -> None:
    """Настоящий XLSX из data/ читается в непустой список словарей с нужными полями."""
    transactions = read_excel_transactions(EXCEL_PATH)

    assert transactions
    assert {"id", "state", "date", "amount", "currency_code", "description"} <= set(transactions[0])
    assert len(transactions) == len(read_csv_transactions(CSV_PATH))
