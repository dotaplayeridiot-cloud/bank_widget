"""Поиск операций по описанию и подсчёт операций по категориям."""

import re
from collections import Counter
from typing import Any


def process_bank_search(data: list[dict[str, Any]], search: str) -> list[dict[str, Any]]:
    """Вернуть операции, в описании которых встречается заданная строка.

    Поиск выполняется библиотекой re без учёта регистра, поэтому строка
    может быть регулярным выражением. Если выражение некорректно, оно
    используется как обычная подстрока. Операции без описания пропускаются,
    порядок операций сохраняется, исходные данные не изменяются.
    """
    try:
        pattern = re.compile(search, re.IGNORECASE)
    except re.error:
        pattern = re.compile(re.escape(search), re.IGNORECASE)

    found: list[dict[str, Any]] = []
    for transaction in data:
        description = transaction.get("description")
        if isinstance(description, str) and pattern.search(description):
            found.append(transaction)
    return found


def process_bank_operations(data: list[dict[str, Any]], categories: list[str]) -> dict[str, int]:
    """Посчитать количество операций для каждой категории из списка.

    Категория операции хранится в поле description и сравнивается точно.
    Возвращается словарь, в котором ключи — все переданные категории
    (в том же порядке, даже если операций не найдено и значение равно нулю),
    а значения — количество операций в каждой категории.
    """
    descriptions = Counter(
        transaction["description"]
        for transaction in data
        if isinstance(transaction.get("description"), str)
    )
    return {category: descriptions.get(category, 0) for category in categories}
