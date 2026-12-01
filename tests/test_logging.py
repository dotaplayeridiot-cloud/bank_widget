"""Проверки настройки и работы логирования модулей masks и utils."""

import logging
import re
from pathlib import Path

import pytest

from src import masks, utils

DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "operations.json"
SRC_DIR = Path(__file__).resolve().parents[1] / "src"


def _formatted_sample(handler: logging.FileHandler, name: str, pathname: Path) -> str:
    """Отформатировать тестовую запись через форматер обработчика модуля."""
    formatter = handler.formatter
    assert formatter is not None
    record = logging.LogRecord(
        name=name,
        level=logging.INFO,
        pathname=str(pathname),
        lineno=1,
        msg="проверка формата",
        args=(),
        exc_info=None,
    )
    return formatter.format(record)


def test_masks_logger_configured() -> None:
    """Логер masks пишет в masks.log и содержит время, модуль, уровень и сообщение."""
    assert masks.logger.level == logging.DEBUG
    assert masks.file_handler in masks.logger.handlers
    assert masks.file_handler.mode == "w"
    assert masks.file_handler.baseFilename.endswith("masks.log")
    assert masks.file_handler.formatter is not None

    formatted = _formatted_sample(masks.file_handler, "masks", SRC_DIR / "masks.py")
    assert re.search(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}", formatted)
    assert "masks" in formatted
    assert "INFO" in formatted
    assert "проверка формата" in formatted


def test_utils_logger_configured() -> None:
    """Логер utils пишет в utils.log с тем же форматом записи."""
    assert utils.logger.level == logging.DEBUG
    assert utils.file_handler in utils.logger.handlers
    assert utils.file_handler.mode == "w"
    assert utils.file_handler.baseFilename.endswith("utils.log")
    assert utils.file_handler.formatter is not None

    formatted = _formatted_sample(utils.file_handler, "utils", SRC_DIR / "utils.py")
    assert re.search(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}", formatted)
    assert "utils" in formatted
    assert "INFO" in formatted
    assert "проверка формата" in formatted


def test_masks_success_is_logged() -> None:
    """Успешное маскирование попадает в masks.log с уровнем INFO."""
    masks.get_mask_card_nubmer("7000792289606361")
    masks.file_handler.flush()

    content = (masks.LOG_DIR / "masks.log").read_text(encoding="utf-8")
    assert "INFO" in content
    assert "Номер карты успешно замаскирован" in content


def test_masks_error_is_logged() -> None:
    """Ошибка маскирования счета пишется в masks.log с уровнем ERROR."""
    with pytest.raises(ValueError, match="минимум 4 цифры"):
        masks.get_mask_account("12")
    masks.file_handler.flush()

    content = (masks.LOG_DIR / "masks.log").read_text(encoding="utf-8")
    assert "ERROR" in content
    assert "Номер счета отклонён" in content


def test_utils_success_is_logged() -> None:
    """Успешная загрузка транзакций пишется в utils.log с уровнем INFO."""
    assert utils.load_transactions(DATA_PATH)
    utils.file_handler.flush()

    content = (utils.LOG_DIR / "utils.log").read_text(encoding="utf-8")
    assert "INFO" in content
    assert "Загружено транзакций" in content


def test_utils_error_is_logged() -> None:
    """Отсутствующий файл пишется в utils.log с уровнем ERROR."""
    assert utils.load_transactions(DATA_PATH.with_name("missing.json")) == []
    utils.file_handler.flush()

    content = (utils.LOG_DIR / "utils.log").read_text(encoding="utf-8")
    assert "ERROR" in content
    assert "не найден" in content
