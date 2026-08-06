import json

import pandas as pd  # type: ignore
from pytest_mock import MockerFixture

from src.services import get_cashback_analysis


def test_get_cashback_analysis(
    mocker: MockerFixture, cards_data: pd.DataFrame, mock_excel_file_path: str, target_date: dict
) -> None:
    """Тест успешного расчета кешбэка за конкретный месяц"""

    # 1. Мокаем чтение Excel
    mocker.patch("src.services.get_transactions_from_excel", return_value=cards_data)

    # Вызываем функцию (год и месяц берем из данных фикстуры target_date)
    result_json = get_cashback_analysis(mock_excel_file_path, target_date.get("year"), target_date.get("month"))  # type: ignore
    result = json.loads(result_json)

    # 2. Проверки
    assert result["Супермаркеты"] == 50.0
    # 5% от 100 = 5.0 (проверка на обработку категории None)
    assert result["Без категории"] == 25.0

    # Проверяем, что пополнение счета не попало в расчет
    assert sum(result.values()) < 500


def test_get_cashback_analysis_empty(mocker: MockerFixture, target_date: dict) -> None:
    """Тест работы с пустыми данными"""
    mocker.patch("src.services.get_transactions_from_excel", return_value=pd.DataFrame())

    result = get_cashback_analysis("mock.xlsx", target_date.get("year"), target_date.get("month"))  # type: ignore
    assert result == "{}"
