"""Маскирование реквизитов банковских карт и счетов."""

import logging
from pathlib import Path

LOG_DIR = Path(__file__).resolve().parents[1] / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)
logger.handlers.clear()

file_handler = logging.FileHandler(LOG_DIR / "masks.log", mode="w", encoding="utf-8")
file_formatter = logging.Formatter("%(asctime)s - %(module)s - %(levelname)s - %(message)s")
file_handler.setFormatter(file_formatter)
logger.addHandler(file_handler)


def get_mask_card_nubmer(card_number: str) -> str:
    """Маскирует номер банковской карты."""
    logger.debug("Маскирование карты: получено %d символов", len(card_number))
    if not card_number.isdigit() or len(card_number) != 16:
        logger.error("Номер карты отклонён: ожидалось 16 цифр, получено %d символов", len(card_number))
        raise ValueError("Номер карты должен состоять из 16 цифр")

    masked_number = f"{card_number[:4]} {card_number[4:6]}** **** {card_number[-4:]}"
    logger.info("Номер карты успешно замаскирован: %s", masked_number)
    return masked_number


def get_mask_account(account_number: str) -> str:
    """Маскирует номер банковского счета."""
    logger.debug("Маскирование счета: получено %d символов", len(account_number))
    if not account_number.isdigit() or len(account_number) < 4:
        logger.error("Номер счета отклонён: ожидалось минимум 4 цифры, получено %d символов", len(account_number))
        raise ValueError("Номер счета должен содержать минимум 4 цифры")

    masked_number = f"**{account_number[-4:]}"
    logger.info("Номер счета успешно замаскирован: %s", masked_number)
    return masked_number
