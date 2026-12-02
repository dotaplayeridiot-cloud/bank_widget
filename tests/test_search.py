"""Поиск операций по описанию и подсчёт операций по категориям."""

from copy import deepcopy
from typing import Any

import pytest

from src.search import process_bank_operations, process_bank_search

TRANSACTIONS: list[dict[str, Any]] = [
    {"id": 1, "description": "Перевод организации"},
    {"id": 2, "description": "Перевод с карты на карту"},
    {"id": 3, "description": "Открытие вклада"},
    {"id": 4, "description": "Перевод организации"},
    {"id": 5},
    {"id": 6, "description": None},
]


def _ids(transactions: list[dict[str, Any]]) -> list[int]:
    """Вернуть идентификаторы найденных операций для коротких проверок."""
    return [transaction["id"] for transaction in transactions]


@pytest.mark.parametrize(
    "search, expected",
    [
        ("перевод", [1, 2, 4]),
        ("ПЕРЕВОД ОРГАНИЗАЦИИ", [1, 4]),
        ("^Открытие", [3]),
        ("карты", [2]),
        ("ипотека", []),
        ("", [1, 2, 3, 4]),
    ],
)
def test_process_bank_search(search: str, expected: list[int]) -> None:
    """Строка ищется без учёта регистра, поддерживаются регулярные выражения."""
    assert _ids(process_bank_search(TRANSACTIONS, search)) == expected


def test_process_bank_search_keeps_order_and_input() -> None:
    """Порядок операций сохраняется, исходный список не меняется."""
    original = deepcopy(TRANSACTIONS)

    found = process_bank_search(TRANSACTIONS, "перевод")

    assert _ids(found) == [1, 2, 4]
    assert found[0] is TRANSACTIONS[0]
    assert TRANSACTIONS == original


def test_process_bank_search_invalid_regex() -> None:
    """Некорректное регулярное выражение ищется как обычная подстрока."""
    transactions = [{"id": 1, "description": "Перевод (срочный)"}, {"id": 2, "description": "Перевод"}]

    assert _ids(process_bank_search(transactions, "(")) == [1]


@pytest.mark.parametrize(
    "categories, expected",
    [
        (["Перевод организации", "Открытие вклада"], {"Перевод организации": 2, "Открытие вклада": 1}),
        (["Перевод с карты на карту"], {"Перевод с карты на карту": 1}),
        (["Ипотека"], {"Ипотека": 0}),
        ([], {}),
    ],
)
def test_process_bank_operations(categories: list[str], expected: dict[str, int]) -> None:
    """Counter считает операции по description, отсутствующие категории дают 0."""
    assert process_bank_operations(TRANSACTIONS, categories) == expected


def test_process_bank_operations_empty_data() -> None:
    """Для пустого списка операций все категории получают ноль."""
    assert process_bank_operations([], ["Перевод организации", "Открытие вклада"]) == {
        "Перевод организации": 0,
        "Открытие вклада": 0,
    }
