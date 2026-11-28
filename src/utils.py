"""Чтение финансовых транзакций из JSON-файла."""

import json
from os import PathLike
from typing import Any


def load_transactions(file_path: str | PathLike[str]) -> list[dict[str, Any]]:
    """Прочитать UTF-8 JSON и вернуть словари транзакций в исходном порядке.

    Для отсутствующего, пустого, повреждённого файла или корневого значения
    другого типа возвращается пустой список. Элементы списка, которые
    не являются словарями, пропускаются. Другие ошибки доступа не скрываются.
    """
    try:
        with open(file_path, encoding="utf-8") as json_file:
            data = json.load(json_file)
    except (FileNotFoundError, json.JSONDecodeError, UnicodeDecodeError):
        return []
    if not isinstance(data, list):
        return []
    return [item for item in data if isinstance(item, dict)]
