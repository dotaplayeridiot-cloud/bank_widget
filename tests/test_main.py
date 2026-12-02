"""Сценарии интерактивной программы из модуля main."""

from typing import Any

import pytest

import main as main_module

TRANSACTIONS: list[dict[str, Any]] = [
    {
        "id": 1,
        "state": "EXECUTED",
        "date": "2019-12-08T00:00:00",
        "description": "Открытие вклада",
        "to": "Счет 4321",
        "operationAmount": {"amount": "40542", "currency": {"name": "руб.", "code": "RUB"}},
    },
    {
        "id": 2,
        "state": "EXECUTED",
        "date": "2019-11-12T00:00:00",
        "description": "Перевод с карты на карту",
        "from": "MasterCard 7771271234563727",
        "to": "Visa Platinum 1293381234569203",
        "operationAmount": {"amount": "130", "currency": {"name": "USD", "code": "USD"}},
    },
    {
        "id": 3,
        "state": "CANCELED",
        "date": "2019-10-01T00:00:00",
        "description": "Перевод организации",
        "to": "Счет 0034",
        "operationAmount": {"amount": "8390", "currency": {"name": "руб.", "code": "RUB"}},
    },
]


def _prepare(monkeypatch: pytest.MonkeyPatch, answers: list[str], transactions: list[dict[str, Any]]) -> None:
    """Подменить источник данных и последовательные ответы пользователя."""
    monkeypatch.setattr(main_module, "_read_transactions", lambda choice: transactions)
    iterator = iter(answers)
    monkeypatch.setattr("builtins.input", lambda *args: next(iterator))


def test_full_scenario(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    """Полный сценарий: JSON, фильтр по статусу, без сортировки и фильтров."""
    _prepare(monkeypatch, ["1", "executed", "нет", "нет", "нет"], TRANSACTIONS)

    main_module.main()
    output = capsys.readouterr().out

    assert "Привет! Добро пожаловать в программу работы с банковскими транзакциями." in output
    assert "Для обработки выбран JSON-файл." in output
    assert 'Операции отфильтрованы по статусу "EXECUTED"' in output
    assert "Всего банковских операций в выборке: 2" in output
    assert "08.12.2019 Открытие вклада" in output
    assert "Счет **4321" in output
    assert "Сумма: 40542 руб." in output
    assert "MasterCard 7771 27** **** 3727 -> Visa Platinum 1293 38** **** 9203" in output
    assert "Сумма: 130 USD" in output


def test_invalid_status_returns_to_prompt(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    """Неверный статус не роняет программу и возвращает к вводу."""
    _prepare(monkeypatch, ["1", "test", "canceled", "нет", "нет", "нет"], TRANSACTIONS)

    main_module.main()
    output = capsys.readouterr().out

    assert 'Статус операции "test" недоступен.' in output
    assert "Доступные для фильтровки статусы: EXECUTED, CANCELED, PENDING" in output
    assert 'Операции отфильтрованы по статусу "CANCELED"' in output
    assert "Всего банковских операций в выборке: 1" in output


def test_invalid_menu_returns_to_prompt(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    """Неверный пункт меню повторяет запрос, затем выбирается CSV."""
    _prepare(monkeypatch, ["9", "2", "EXECUTED", "нет", "нет", "нет"], TRANSACTIONS)

    main_module.main()
    output = capsys.readouterr().out

    assert "Некорректный пункт меню. Введите 1, 2 или 3." in output
    assert "Для обработки выбран CSV-файл." in output


def test_xlsx_source(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    """Выбор третьего пункта меню читает XLSX-файл."""
    _prepare(monkeypatch, ["3", "EXECUTED", "нет", "нет", "нет"], TRANSACTIONS)

    main_module.main()
    assert "Для обработки выбран XLSX-файл." in capsys.readouterr().out


def test_empty_selection_message(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    """Пустая выборка выводит сообщение вместо списка операций."""
    _prepare(monkeypatch, ["1", "PENDING", "нет", "нет", "нет"], TRANSACTIONS)

    main_module.main()
    output = capsys.readouterr().out

    assert "Не найдено ни одной транзакции, подходящей под ваши условия фильтрации" in output
    assert "Всего банковских операций в выборке" not in output


def test_sort_by_date_ascending(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    """Сортировка по возрастанию выводит старые операции первыми."""
    _prepare(monkeypatch, ["1", "EXECUTED", "да", "по возрастанию", "нет", "нет"], TRANSACTIONS)

    main_module.main()
    output = capsys.readouterr().out

    assert output.index("12.11.2019 Перевод с карты на карту") < output.index("08.12.2019 Открытие вклада")


def test_sort_by_date_descending(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    """Сортировка по убыванию выводит новые операции первыми."""
    _prepare(monkeypatch, ["1", "EXECUTED", "да", "по убыванию", "нет", "нет"], TRANSACTIONS)

    main_module.main()
    output = capsys.readouterr().out

    assert output.index("08.12.2019 Открытие вклада") < output.index("12.11.2019 Перевод с карты на карту")


def test_rub_only_filter(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    """Фильтр рублевых транзакций оставляет только операции с кодом RUB."""
    _prepare(monkeypatch, ["1", "EXECUTED", "нет", "да", "нет"], TRANSACTIONS)

    main_module.main()
    output = capsys.readouterr().out

    assert "Всего банковских операций в выборке: 1" in output
    assert "Открытие вклада" in output
    assert "Перевод с карты на карту" not in output


def test_search_filter(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    """Фильтр по слову в описании оставляет подходящие операции."""
    _prepare(monkeypatch, ["1", "EXECUTED", "нет", "нет", "да", "вклада"], TRANSACTIONS)

    main_module.main()
    output = capsys.readouterr().out

    assert "Всего банковских операций в выборке: 1" in output
    assert "Открытие вклада" in output
    assert "Перевод с карты на карту" not in output


def test_real_json_file(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    """Без подмены источника main читает настоящий data/operations.json."""
    iterator = iter(["1", "EXECUTED", "нет", "нет", "нет"])
    monkeypatch.setattr("builtins.input", lambda *args: next(iterator))

    main_module.main()
    output = capsys.readouterr().out

    assert "Всего банковских операций в выборке:" in output
    assert "Сумма:" in output
