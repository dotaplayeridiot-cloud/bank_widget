# Bank Widget

Учебный проект виджета банковских операций клиента. Маскирует реквизиты,
преобразует даты, фильтрует операции по статусу и сортирует их по дате.

## Установка

Требуются Python 3.15 и Poetry. Откройте папку проекта в PyCharm,
выберите интерпретатор Poetry и установите зависимости:

```bash
poetry install --with dev,lint
```

## Структура

- `src/masks.py` — маскировка карт и счетов, логирование в `logs/masks.log`.
- `src/widget.py` — маскировка строки с реквизитами и форматирование даты.
- `src/processing.py` — фильтрация и сортировка операций.
- `src/generators.py` — ленивые генераторы транзакций и номеров карт.
- `src/decorators.py` — декоратор `log` для записи вызовов функций.
- `src/utils.py` — чтение JSON с транзакциями, логирование в `logs/utils.log`.
- `src/external_api.py` — конвертация суммы транзакции в рубли.
- `src/readers.py` — чтение операций из CSV- и XLSX-файлов.
- `src/search.py` — поиск операций по описанию и подсчёт категорий.
- `main.py` — интерактивная программа работы с транзакциями.
- `tests/` — проверки функций.

## Обработка операций

`filter_by_state(operations, state="EXECUTED")` возвращает новый список
операций с указанным статусом, сохраняя их исходный порядок.
Записи без `state` пропускаются; регистр статуса учитывается.

`sort_by_date(operations, is_reverse=True)` возвращает новый список,
отсортированный по ключу `date`: по умолчанию новые операции идут первыми.
Передайте `is_reverse=False` для сортировки от старых к новым.
Даты должны быть строками ISO 8601 в едином формате, например
`2019-07-03T18:35:29.512364`, как в условиях задания. Ключ `date` обязателен.
При одинаковых датах сохраняется исходный порядок записей.
Обе функции не меняют исходный список и словари; пустой ввод даёт пустой список.

```python
from src.processing import filter_by_state, sort_by_date

operations = [
    {"id": 1, "state": "EXECUTED", "date": "2019-07-03T18:35:29.512364"},
    {"id": 2, "state": "CANCELED", "date": "2018-09-12T21:27:25.241689"},
    {"id": 3, "state": "EXECUTED", "date": "2018-06-30T02:08:58.425572"},
]

executed = filter_by_state(operations)
print([item["id"] for item in executed])  # [1, 3]
print([item["id"] for item in filter_by_state(operations, "CANCELED")])  # [2]
print([item["id"] for item in sort_by_date(operations)])  # [1, 2, 3]
print([item["id"] for item in sort_by_date(operations, False)])  # [3, 2, 1]
```

## Маскировка и даты

```python
from src.widget import get_date, mask_account_card

print(mask_account_card("Visa Platinum 7000792289606361"))
# Visa Platinum 7000 79** **** 6361
print(mask_account_card("Счет 73654108430135874305"))  # Счет **4305
print(get_date("2024-03-11T02:26:18.671407"))  # 11.03.2024
```

## Проверки

В PyCharm можно запустить папку `tests` через Run → pytest.
Для запуска из командной строки в корне проекта:

```bash
poetry run pytest -q
poetry run flake8 src tests
poetry run mypy src tests
poetry run isort --check-only src tests
```

Тесты проверяют статусы EXECUTED/CANCELED, отсутствие совпадений,
оба направления сортировки, равные даты, пустые списки и неизменность ввода.

## Разработка по GitFlow

- `main` — основная ветка.
- `develop` — ветка разработки.
- `feature/homework_10_1` — домашняя работа по продвинутому Git.

Изменения оформляются отдельными коммитами. Для проверки домашней работы
создаётся pull request из `feature/homework_10_1` в `develop`.
Файлы IDE, виртуальные окружения и кеши исключены через `.gitignore`.

## Тестирование — домашняя работа 10.2

Тесты разделены по модулям: `test_masks.py`, `test_widget.py` и
`test_processing.py`. Общие фикстуры в `tests/conftest.py` создают независимые
наборы операций для каждого теста. Параметризация охватывает номера карт
и счетов, допустимые и ошибочные даты, статусы и направления сортировки.
Проверяются исключения, граничные значения, устойчивость сортировки
и отсутствие изменения исходных данных.

```bash
poetry install --with dev,lint
poetry run pytest
```

Настройки pytest автоматически включают pytest-cov, измерение покрытия
строк и ветвлений, вывод пропущенных строк и HTML-отчёт. Минимальный порог
81% обеспечивает требование покрытия выше 80%; при снижении запуск завершается ошибкой.
Текущий результат: **71 тест, 100% покрытия строк и ветвлений модуля src**.

Отчёт находится в [coverage_html/index.html](coverage_html/index.html).
Скачайте репозиторий и откройте этот файл в браузере. Папка отчёта добавлена
в Git по требованию задания; файл `.coverage` и кеши остаются игнорируемыми.
Для обновления отчёта повторно запустите `poetry run pytest`.
В PyCharm можно запустить папку `tests` через Run: используются те же настройки.

Сортировка использует сравнение строк: для хронологического порядка нужны
даты ISO 8601 в едином формате. Некорректные строки не проверяются парсером;
это существующее поведение отдельно зафиксировано тестами.
Функция маски карты сохраняет историческое имя `get_mask_card_nubmer`.

Работа 10.2 ведётся в отдельной ветке `feature/homework_10_2`, созданной
от `develop` с включением функционала 10.1. Новый PR направлен в `develop`.
Ветка и PR домашней работы 10.1 сохраняются без изменений для проверки.

## Генераторы (домашняя работа 11.1)

Модуль `src/generators.py` обрабатывает данные лениво, по одному элементу.

- `filter_by_currency(transactions, currency)` возвращает итератор транзакций
  с заданным кодом валюты (регистр учитывается), сохраняя исходный порядок.
- `transaction_descriptions(transactions)` выдаёт описания через `yield`, включая повторения.
- `card_number_generator(start, stop)` выдаёт номера от `start` до `stop` включительно:
  16 цифр с ведущими нулями, разделённые на четыре группы пробелами.
  Допустимые границы: 1–9999999999999999. Вне диапазона при переборе возникает
  `ValueError`; при `start > stop` результат пуст.

Пустой список транзакций даёт пустой итератор. Функции не меняют исходные данные.
Ожидается структура транзакций из задания: `operationAmount.currency.code`
и строковое поле `description`; отсутствие обязательного поля вызывает `KeyError`
при чтении соответствующего элемента.

```python
from src.generators import card_number_generator, filter_by_currency, transaction_descriptions

transactions = [
    {"operationAmount": {"currency": {"code": "USD"}}, "description": "Перевод организации"},
    {"operationAmount": {"currency": {"code": "RUB"}}, "description": "Перевод со счета на счет"},
]

usd = filter_by_currency(transactions, "USD")
print(next(usd)["description"])  # Перевод организации
print(list(transaction_descriptions(transactions)))
# ["Перевод организации", "Перевод со счета на счет"]
for number in card_number_generator(start=1, stop=2):
    print(number)
# 0000 0000 0000 0001
# 0000 0000 0000 0002
```

Тесты генераторов используют fixture и параметризацию: USD/RUB, отсутствие
совпадений, пустой ввод, повторения, ленивость, формат и границы номеров.
`poetry run pytest -q` запускает все тесты и обновляет HTML-отчёт
`coverage_html/index.html`. Настроен порог покрытия выше 80% (минимум 81%).

Работа 11.1 оформляется отдельным PR из `feature/homework_11_1` в `develop`.

## Декоратор log (домашняя работа 11.2)

Модуль `src/decorators.py` содержит параметризованный декоратор `log`.
`@log()` пишет в консоль, `@log(filename="mylog.txt")` — в файл UTF-8
в режиме добавления. Файл создаётся автоматически, родительская папка
должна существовать; относительный путь считается от рабочей папки программы.

Для каждого вызова записываются начало и конец с локальным временем ISO 8601
и часовым поясом, имя функции и входные аргументы. При успехе выводятся
`имя ok` и результат, при ошибке — тип и текст исключения, `args` и `kwargs`.
После логирования исходное исключение передаётся дальше. Возвращаемый объект,
имя, docstring и аннотации функции сохраняются благодаря `functools.wraps`.

```python
from src.decorators import log

@log(filename="mylog.txt")
def my_function(x: int, y: int) -> int:
    """Сложить два числа."""
    return x + y

assert my_function(1, 2) == 3
```

Пример файла (время зависит от момента вызова):

```text
my_function start: 2026-11-27T01:00:00+03:00. Inputs: (1, 2), {}
my_function ok
my_function result: 3
my_function end: 2026-11-27T01:00:00+03:00
```

Пример консольного логирования ошибки:

```python
@log()
def divide(x: int, y: int) -> float:
    """Разделить два числа."""
    return x / y

try:
    divide(1, 0)
except ZeroDivisionError:
    pass  # Ошибка уже записана; вызывающий код решает, как её обработать.
```

Между записями `start` и `end` появится строка:
`divide error: ZeroDivisionError. Inputs: (1, 0), {}. Error: division by zero`.

Тесты в `tests/test_decorators.py` используют `capsys`, `tmp_path` и
параметризацию. Проверяются оба назначения логов, исключения, кириллица,
добавление в существующий файл, метаданные и сохранность возвращаемого объекта.
`poetry run pytest -q` запускает все тесты и обновляет отчёт
`coverage_html/index.html` с порогом покрытия 81%.
Работа сдаётся отдельным PR из `feature/homework_11_2` в `develop`.

## Домашняя работа 12.1: JSON и конвертация валют

Установите зависимости: `poetry install`. Файл `data/operations.json`
скачан без изменений из [материалов задания](https://drive.google.com/file/d/1C0bUdTxUhck-7BoqXSR1wIEp33BH5YXy/view).
Он содержит 101 элемент, включая пустой словарь.

`src.utils.load_transactions(path)` читает UTF-8 JSON и возвращает список
словарей в исходном порядке. Для пустого, отсутствующего, повреждённого файла
или корневого значения не-списка возвращается `[]`. Не-словари внутри списка
пропускаются; пустые словари сохраняются. Ошибки доступа не скрываются.

`src.external_api.convert_to_rub(transaction)` возвращает `float`.
Для RUB запрос не нужен; USD/EUR конвертируются через
[Exchange Rates Data API](https://marketplace.apilayer.com/exchangerates_data-api/tabs/api_docs)
(`GET /convert`, заголовок `apikey`, таймаут 10 секунд).
Используется текущий курс: историческая дата транзакции не передаётся.

Перед конвертацией USD/EUR скопируйте `.env.example` в `.env` в корне проекта
и заполните `EXCHANGE_RATES_API_KEY` своим ключом APILayer.
Переменная окружения имеет приоритет перед файлом. Реальный ключ не входит
в репозиторий; `.env` и его локальные варианты игнорируются Git.
Без ключа конвертация валют выдаст `RuntimeError`; чтение JSON, RUB и тесты
работают без ключа. Неподдерживаемая валюта и неверный ответ API вызывают
`ValueError`, ошибки HTTP/сети передаются вызывающему коду.

```python
from src.external_api import convert_to_rub
from src.utils import load_transactions

transactions = load_transactions("data/operations.json")
for transaction in transactions:
    if "operationAmount" in transaction:
        print(convert_to_rub(transaction))
        break
```

Проверки:

```bash
poetry run pytest
poetry run flake8 src tests
poetry run mypy src tests
poetry run isort --check-only src tests
```

Новые тесты используют `Mock`, `mock_open` и `patch` для файлов,
окружения и HTTP-ответов. Проверяются USD/EUR/RUB, параметры запроса,
загрузка ключа, ошибки сети/HTTP/JSON и некорректные ответы.
Настоящие сетевые запросы в тестах не выполняются.
HTML-отчёт покрытия: `coverage_html/index.html`.
Новая работа сдаётся отдельным PR из `feature/homework_12_1` в `develop`.

## Домашняя работа 12.2: логирование

В `src/masks.py` и `src/utils.py` настроены отдельные логеры библиотеки `logging`.
У каждого модуля свой `file_handler` и свой `file_formatter`, поэтому записи
модулей не смешиваются:

| Модуль | Логер | Файл логов |
| --- | --- | --- |
| `src/masks.py` | `masks` | `logs/masks.log` |
| `src/utils.py` | `utils` | `logs/utils.log` |

Формат записи включает метку времени, название модуля, уровень серьёзности
и сообщение:

```text
2026-12-01 03:00:00,123 - masks - INFO - Номер карты успешно замаскирован: 7000 79** **** 6361
```

Уровень логирования — `DEBUG`, то есть не ниже требуемого. Обработчики открывают
файлы в режиме `w`, поэтому лог перезаписывается при каждом запуске приложения.
Папка `logs/` создаётся автоматически в корне проекта и не попадает в Git.

Логируются успешные вызовы (`INFO`), пропущенные не-словари в JSON (`WARNING`)
и все ошибочные ветки (`ERROR`): неверный номер карты или счёта, отсутствующий
файл, повреждённый JSON, неверная кодировка, корневое значение не-список.
Исключения по-прежнему выбрасываются — логирование их не скрывает.
Полные номера карт и счетов в лог не пишутся: только результат маскирования
и длина входной строки.

```python
from src.masks import get_mask_account

get_mask_account("73654108430135874305")  # **4305, запись INFO в logs/masks.log
```

Проверки:

```bash
poetry run pytest
poetry run flake8 src tests
poetry run mypy src tests
poetry run isort --check-only src tests
```

Тесты `tests/test_logging.py` проверяют уровень логеров, наличие `file_handler`,
режим перезаписи, состав формата и фактическое появление записей `INFO` и `ERROR`
в файлах логов. Работа сдаётся отдельным PR из `feature/homework_12_2` в `develop`.

## Домашняя работа 13.1: чтение CSV и Excel

Модуль `src/readers.py` читает финансовые операции из табличных файлов через
`pandas` и возвращает список словарей — по одному на каждую строку файла.

- `read_csv_transactions(path)` — читает CSV через `pandas.read_csv`.
- `read_excel_transactions(path)` — читает первый лист XLSX через `pandas.read_excel`.

Аргумент — путь к файлу строкой или `Path`. Ключи словарей совпадают с названиями
колонок, порядок строк сохраняется. Ошибки чтения (отсутствующий, пустой или
повреждённый файл) не скрываются и передаются вызывающему коду.

```python
from src.readers import read_csv_transactions, read_excel_transactions

csv_transactions = read_csv_transactions("data/transactions.csv")
excel_transactions = read_excel_transactions("data/transactions_excel.xlsx")
print(csv_transactions[0]["description"], excel_transactions[0]["amount"])
```

Файлы `data/transactions.csv` и `data/transactions_excel.xlsx` собраны из
`data/operations.json`: 100 операций с плоской структурой `id`, `state`, `date`,
`amount`, `currency_name`, `currency_code`, `from`, `to`, `description`.

Зависимости `pandas` и `openpyxl` добавлены в `pyproject.toml`, `pandas-stubs` —
в группу `lint`; `poetry.lock` обновлён.

Тесты `tests/test_readers.py` подменяют `pandas.read_csv` и `pandas.read_excel`
через `Mock` и `patch`: проверяются передача пути, преобразование в список
словарей, проброс ошибок и чтение реальных файлов из `data/`.

Проверки:

```bash
poetry run pytest
poetry run flake8 src tests
poetry run mypy src tests
poetry run isort --check-only src tests
```

Работа сдаётся отдельным PR из `feature/homework_13_1` в `develop`.

## Домашняя работа 13.2: поиск по описанию и интерактивный режим

Модуль `src/search.py`:

- `process_bank_search(data, search)` возвращает операции, в описании которых
  встречается строка `search`. Поиск выполняется через `re` без учёта регистра,
  поэтому строка может быть регулярным выражением; некорректное выражение
  трактуется как обычная подстрока.
- `process_bank_operations(data, categories)` считает через `Counter` количество
  операций по каждой категории из поля `description` и возвращает словарь
  «категория → количество». Категории без операций получают `0`.

Модуль `main.py` связывает функциональность проекта в интерактивный сценарий:
выбор источника (JSON, CSV или XLSX), фильтрация по статусу с повторным вводом
при ошибке, сортировка по дате (по возрастанию или убыванию), фильтр только
рублёвых операций, поиск по слову в описании и вывод итоговых карточек операций
с маскированными реквизитами. Пустая выборка даёт сообщение
«Не найдено ни одной транзакции, подходящей под ваши условия фильтрации».

Запуск:

```bash
poetry run python main.py
```

Тесты `tests/test_search.py` проверяют регистр, регулярные выражения, пустой
поиск и подсчёт категорий. Тесты `tests/test_main.py` проходят полный сценарий,
неверный статус и пункт меню, сортировку, фильтры и пустую выборку: ввод
подменяется через `input`, вывод проверяется через `capsys`.
Работа сдаётся отдельным PR из `feature/homework_13_2` в `develop`.
