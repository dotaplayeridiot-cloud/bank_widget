"""Проверки чтения JSON с подменой файлов и реальными UTF-8 данными."""

import json
from pathlib import Path
from typing import Any
from unittest.mock import Mock, mock_open, patch

import pytest

from src.utils import load_transactions


@pytest.mark.parametrize("path", ["operations.json", Path("operations.json")])
def test_load_transactions(path: str | Path) -> None:
    """Путь передаётся в open, а словари сохраняются без изменений."""
    transactions = [{"id": 1, "description": "Перевод"}, {}, {"id": 2}]
    mocked_file = mock_open(read_data=json.dumps(transactions, ensure_ascii=False))
    with patch("builtins.open", mocked_file):
        assert load_transactions(path) == transactions
    mocked_file.assert_called_once_with(path, encoding="utf-8")
    mocked_file.return_value.__exit__.assert_called_once()


@pytest.mark.parametrize("content", ["", "  ", "{broken", "{}", "null", "42", '"text"', "true", "[]"])
def test_empty_or_invalid_json(content: str) -> None:
    """Пустой, повреждённый JSON и не-список дают пустой список."""
    with patch("builtins.open", mock_open(read_data=content)):
        assert load_transactions("operations.json") == []


def test_missing_file() -> None:
    """Отсутствующий файл не вызывает исключение."""
    opener = Mock(side_effect=FileNotFoundError)
    with patch("builtins.open", opener):
        assert load_transactions("missing.json") == []
    opener.assert_called_once()


def test_skip_non_dictionary_items() -> None:
    """Не-словари пропускаются, в том числе среди валидных транзакций."""
    content: list[Any] = [{"id": 1}, None, 2, "text", [], {}, {"id": 3}]
    with patch("builtins.open", mock_open(read_data=json.dumps(content))):
        assert load_transactions("operations.json") == [{"id": 1}, {}, {"id": 3}]


def test_invalid_encoding(tmp_path: Path) -> None:
    """Некорректная UTF-8 последовательность не считается транзакцией."""
    path = tmp_path / "invalid.json"
    path.write_bytes(b"\xff")
    assert load_transactions(path) == []


def test_permission_error_propagates() -> None:
    """Ошибка доступа отличается от отсутствующего файла."""
    with patch("builtins.open", side_effect=PermissionError), pytest.raises(PermissionError):
        load_transactions("private.json")


def test_read_real_utf8_file(tmp_path: Path) -> None:
    """Функция действительно читает UTF-8 файл по Path."""
    path = tmp_path / "operations.json"
    transactions = [{"description": "Перевод организации", "id": 42}]
    path.write_text(json.dumps(transactions, ensure_ascii=False), encoding="utf-8")
    assert load_transactions(path) == transactions
