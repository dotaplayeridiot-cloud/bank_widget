"""Чтение финансовых транзакций из JSON-файла."""

import json
import logging
from os import PathLike
from pathlib import Path
from typing import Any

LOG_DIR = Path(__file__).resolve().parents[1] / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)
logger.handlers.clear()

file_handler = logging.FileHandler(LOG_DIR / "utils.log", mode="w", encoding="utf-8")
file_formatter = logging.Formatter("%(asctime)s - %(module)s - %(levelname)s - %(message)s")
file_handler.setFormatter(file_formatter)
logger.addHandler(file_handler)


def load_transactions(file_path: str | PathLike[str]) -> list[dict[str, Any]]:
    """Прочитать UTF-8 JSON и вернуть словари транзакций в исходном порядке.

    Для отсутствующего, пустого, повреждённого файла или корневого значения
    другого типа возвращается пустой список. Элементы списка, которые
    не являются словарями, пропускаются. Другие ошибки доступа не скрываются.
    """
    logger.debug("Чтение транзакций из файла: %s", file_path)
    try:
        with open(file_path, encoding="utf-8") as json_file:
            data = json.load(json_file)
    except FileNotFoundError:
        logger.error("Файл с транзакциями не найден: %s", file_path)
        return []
    except json.JSONDecodeError:
        logger.error("Файл содержит некорректный JSON: %s", file_path)
        return []
    except UnicodeDecodeError:
        logger.error("Файл не соответствует кодировке UTF-8: %s", file_path)
        return []
    if not isinstance(data, list):
        logger.error("Корневое значение JSON не является списком: %s", file_path)
        return []

    transactions = [item for item in data if isinstance(item, dict)]
    skipped = len(data) - len(transactions)
    if skipped:
        logger.warning("Пропущено записей, не являющихся словарями: %d", skipped)
    logger.info("Загружено транзакций: %d (файл %s)", len(transactions), file_path)
    return transactions
