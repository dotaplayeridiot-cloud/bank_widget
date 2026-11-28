"""Конвертация суммы транзакции через Exchange Rates Data API."""

import math
import os
from pathlib import Path
from typing import Any

import requests
from dotenv import load_dotenv

API_URL = "https://api.apilayer.com/exchangerates_data/convert"
ENV_PATH = Path(__file__).resolve().parents[1] / ".env"


def convert_to_rub(transaction: dict[str, Any]) -> float:
    """Вернуть сумму operationAmount в рублях, не изменяя транзакцию.

    RUB возвращается без API; USD и EUR конвертируются по текущему курсу.
    EXCHANGE_RATES_API_KEY читается из окружения или корневого .env.
    Ошибки HTTP/сети передаются вызывающему коду; отсутствие ключа вызывает
    RuntimeError, неподдерживаемая валюта или неверный ответ API — ValueError.
    """
    amount = float(transaction["operationAmount"]["amount"])
    currency = transaction["operationAmount"]["currency"]["code"]
    if not math.isfinite(amount):
        raise ValueError("Сумма транзакции должна быть конечным числом")
    if currency == "RUB":
        return amount
    if currency not in ("USD", "EUR"):
        raise ValueError(f"Неподдерживаемая валюта: {currency}")

    load_dotenv(ENV_PATH)
    api_key = os.getenv("EXCHANGE_RATES_API_KEY")
    if not api_key:
        raise RuntimeError("Укажите EXCHANGE_RATES_API_KEY в .env или окружении")

    response = requests.get(
        API_URL,
        headers={"apikey": api_key},
        params={"from": currency, "to": "RUB", "amount": amount},
        timeout=10,
    )
    response.raise_for_status()
    data = response.json()
    if not isinstance(data, dict) or data.get("success") is not True:
        raise ValueError("API не выполнил конвертацию")
    result = data.get("result")
    if isinstance(result, bool) or not isinstance(result, (int, float)):
        raise ValueError("API не вернул числовую сумму")
    converted_amount = float(result)
    if not math.isfinite(converted_amount):
        raise ValueError("API вернул некорректную сумму")
    return converted_amount
