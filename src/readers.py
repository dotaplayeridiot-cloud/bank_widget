"""Чтение финансовых транзакций из CSV- и XLSX-файлов с помощью pandas."""

from os import PathLike
from typing import Any, Literal, cast

import pandas as pd

RECORDS_ORIENT: Literal["records"] = "records"


def _data_frame_to_records(data_frame: pd.DataFrame) -> list[dict[str, Any]]:
    """Преобразовать DataFrame в список словарей по строкам."""
    return cast(list[dict[str, Any]], data_frame.to_dict(orient=RECORDS_ORIENT))


def read_csv_transactions(file_path: str | PathLike[str]) -> list[dict[str, Any]]:
    """Прочитать финансовые операции из CSV-файла.

    Принимает путь к CSV-файлу, читает его через ``pandas.read_csv``
    и возвращает список словарей: ключи — названия колонок, значения —
    данные соответствующей строки. Порядок строк сохраняется.

    Ошибки чтения (отсутствующий файл, пустой или повреждённый CSV)
    не скрываются и передаются вызывающему коду.
    """
    data_frame = pd.read_csv(file_path)
    return _data_frame_to_records(data_frame)


def read_excel_transactions(file_path: str | PathLike[str]) -> list[dict[str, Any]]:
    """Прочитать финансовые операции из Excel-файла.

    Принимает путь к XLSX-файлу, читает первый лист через
    ``pandas.read_excel`` и возвращает список словарей: ключи — названия
    колонок, значения — данные соответствующей строки. Порядок строк
    сохраняется.

    Ошибки чтения (отсутствующий файл, пустой или повреждённый XLSX)
    не скрываются и передаются вызывающему коду.
    """
    data_frame = pd.read_excel(file_path)
    return _data_frame_to_records(data_frame)
