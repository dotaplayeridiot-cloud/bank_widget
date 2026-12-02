"""Интерактивная программа работы с банковскими транзакциями."""

from pathlib import Path
from typing import Any

from src.processing import filter_by_state, sort_by_date
from src.readers import read_csv_transactions, read_excel_transactions
from src.search import process_bank_search
from src.utils import load_transactions
from src.widget import get_date, mask_account_card

DATA_DIR = Path(__file__).resolve().parent / "data"
SOURCES: dict[str, tuple[str, Path]] = {
    "1": ("JSON", DATA_DIR / "operations.json"),
    "2": ("CSV", DATA_DIR / "transactions.csv"),
    "3": ("XLSX", DATA_DIR / "transactions_excel.xlsx"),
}
STATUSES: tuple[str, ...] = ("EXECUTED", "CANCELED", "PENDING")
YES_ANSWERS: tuple[str, ...] = ("да", "д", "yes", "y")
MENU = (
    "Привет! Добро пожаловать в программу работы с банковскими транзакциями.\n"
    "Выберите необходимый пункт меню:\n"
    "1. Получить информацию о транзакциях из JSON-файла\n"
    "2. Получить информацию о транзакциях из CSV-файла\n"
    "3. Получить информацию о транзакциях из XLSX-файла"
)


def _read_transactions(choice: str) -> list[dict[str, Any]]:
    """Прочитать операции из источника, выбранного в меню."""
    name, path = SOURCES[choice]
    if name == "JSON":
        return load_transactions(path)
    if name == "CSV":
        return read_csv_transactions(path)
    return read_excel_transactions(path)


def _ask_source() -> str:
    """Запросить пункт меню, пока пользователь не введёт существующий."""
    while True:
        choice = input().strip()
        if choice in SOURCES:
            return choice
        print("Некорректный пункт меню. Введите 1, 2 или 3.")


def _ask_status() -> str:
    """Запросить статус операций, пока пользователь не введёт допустимый."""
    print("Введите статус, по которому необходимо выполнить фильтрацию.")
    print(f"Доступные для фильтровки статусы: {', '.join(STATUSES)}")
    while True:
        answer = input().strip()
        status = answer.upper()
        if status in STATUSES:
            return status
        print(f'Статус операции "{answer}" недоступен.')


def _ask_yes_no(question: str) -> bool:
    """Задать вопрос с ответом да/нет и вернуть True для согласия."""
    print(question)
    return input().strip().lower() in YES_ANSWERS


def _ask_sort(transactions: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Спросить необходимость сортировки и её направление."""
    if not _ask_yes_no("Отсортировать операции по дате? Да/Нет"):
        return transactions
    print("Отсортировать по возрастанию или по убыванию?")
    direction = input().strip().lower()
    return sort_by_date(transactions, is_reverse="убыв" in direction)


def _ask_rub_only(transactions: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Оставить только рублёвые операции, если пользователь этого хочет."""
    if not _ask_yes_no("Выводить только рублевые транзакции? Да/Нет"):
        return transactions
    return [transaction for transaction in transactions if _currency_code(transaction) == "RUB"]


def _ask_search(transactions: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Отфильтровать операции по слову в описании, если пользователь этого хочет."""
    if not _ask_yes_no("Отфильтровать список транзакций по определенному слову в описании? Да/Нет"):
        return transactions
    print("Введите слово для поиска в описании:")
    return process_bank_search(transactions, input().strip())


def _amount_and_currency(transaction: dict[str, Any]) -> tuple[str, str]:
    """Вернуть сумму и подпись валюты для JSON- и табличных транзакций."""
    operation_amount = transaction.get("operationAmount")
    if isinstance(operation_amount, dict):
        amount = operation_amount.get("amount", "")
        currency = operation_amount.get("currency")
        code = currency.get("code", "") if isinstance(currency, dict) else ""
        name = currency.get("name", "") if isinstance(currency, dict) else ""
    else:
        amount = transaction.get("amount", "")
        code = transaction.get("currency_code", "")
        name = transaction.get("currency_name", "")

    display = name if code == "RUB" and isinstance(name, str) and name else code
    return str(amount), str(display)


def _currency_code(transaction: dict[str, Any]) -> str:
    """Вернуть код валюты транзакции независимо от формата файла."""
    operation_amount = transaction.get("operationAmount")
    if isinstance(operation_amount, dict):
        currency = operation_amount.get("currency")
        code = currency.get("code", "") if isinstance(currency, dict) else ""
    else:
        code = transaction.get("currency_code", "")
    return str(code)


def _mask(value: str) -> str:
    """Замаскировать карту или счёт, а при неожиданном формате вернуть как есть."""
    try:
        return mask_account_card(value)
    except ValueError:
        return value


def _format_date(value: str) -> str:
    """Привести дату к виду ДД.ММ.ГГГГ, а при ошибке вернуть исходную строку."""
    try:
        return get_date(value)
    except ValueError:
        return value


def _format_transaction(transaction: dict[str, Any]) -> str:
    """Собрать текстовый блок одной транзакции для вывода в консоль."""
    date = _format_date(str(transaction.get("date", "")))
    description = str(transaction.get("description", ""))
    lines = [f"{date} {description}".strip()]

    source = transaction.get("from")
    target = transaction.get("to")
    if isinstance(source, str) and source:
        lines.append(f"{_mask(source)} -> {_mask(str(target or ''))}")
    else:
        lines.append(_mask(str(target or "")))

    amount, currency = _amount_and_currency(transaction)
    lines.append(f"Сумма: {amount} {currency}".strip())
    return "\n".join(lines)


def _print_transactions(transactions: list[dict[str, Any]]) -> None:
    """Вывести количество найденных операций и карточку каждой из них."""
    if not transactions:
        print("Не найдено ни одной транзакции, подходящей под ваши условия фильтрации")
        return

    print(f"Всего банковских операций в выборке: {len(transactions)}")
    for transaction in transactions:
        print()
        print(_format_transaction(transaction))


def main() -> None:
    """Запустить интерактивный сценарий работы с банковскими транзакциями."""
    print(MENU)
    choice = _ask_source()
    transactions = _read_transactions(choice)
    print(f"Для обработки выбран {SOURCES[choice][0]}-файл.")

    status = _ask_status()
    print(f'Операции отфильтрованы по статусу "{status}"')

    selected = filter_by_state(transactions, status)
    selected = _ask_sort(selected)
    selected = _ask_rub_only(selected)
    selected = _ask_search(selected)

    print("Распечатываю итоговый список транзакций...")
    _print_transactions(selected)


if __name__ == "__main__":
    main()
