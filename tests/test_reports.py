from typing import Any

import pandas as pd  # type: ignore
from pytest_mock import MockerFixture

from src.reports import report_to_file, spending_by_category


def test_spending_by_category(sample_transactions_df: pd.DataFrame) -> Any:
    """Проверка, что функция фильтрует ровно 3 месяца."""

    # Нас интересует период с 30.09.2021 по 31.12.2021
    result = spending_by_category(sample_transactions_df, "Супермаркеты", "31.12.2021")  # type: ignore

    # Проверяем, что даты в результате не старше 30.09.2021
    for date in result["Дата операции"]:
        assert pd.to_datetime(date) >= pd.to_datetime("2021-09-30")


def test_report_to_file_decorator(mocker: MockerFixture, sample_transactions_df: pd.DataFrame) -> None:
    """Проверка, что декоратор вызывает запись в файл"""

    # 1. Мокаем open и json.dump
    mock_open = mocker.patch("builtins.open", mocker.mock_open())
    mock_json_dump = mocker.patch("json.dump")

    # 2. Вызываем функцию
    spending_by_category(sample_transactions_df, "Супермаркеты", "31.12.2021")  # type: ignore

    # 3. Проверяем, что open был вызван
    assert mock_open.called
    assert mock_open.call_args[0][0].startswith("report_spending_by_category_")

    # 4. Проверяем, что json.dump получил данные
    assert mock_json_dump.called


def test_report_to_file_with_custom_name(mocker: MockerFixture, sample_transactions_df: pd.DataFrame) -> None:
    """Тест, что если передать имя файла в декоратор, он создаст файл именно с этим именем"""

    # 1. Мокаем open
    mock_open = mocker.patch("builtins.open", mocker.mock_open())

    # 2. Создаем временную функцию с пользовательским именем файла в декораторе
    @report_to_file(filename="custom_report.json")  # type: ignore
    def simple_report(df: pd.DataFrame) -> pd.DataFrame:
        return df.head(1)

    simple_report(sample_transactions_df)

    # 3. Проверяем, что открылся файл именно с этим именем
    mock_open.assert_called_once_with("custom_report.json", "w", encoding="utf-8")
