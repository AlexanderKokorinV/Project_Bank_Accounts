from datetime import datetime

import pandas as pd  # type: ignore
from pytest_mock import MockerFixture

from src.utils import (get_cards_data, get_currency_rates, get_date_time, get_stock_prices, get_top_transactions,
                       get_transactions_from_excel, get_user_settings)
from tests.conftest import mock_excel_file_path, mock_settings


def test_get_transactions_from_excel(mocker: MockerFixture, mock_excel_file_path: str, mock_df: pd.DataFrame) -> None:
    """Тест успешного чтения корректного excel файла"""
    # 1. Имитируем, что os.path.exists всегда возвращает True
    mocker.patch("os.path.exists", return_value=True)

    # 2. Имитируем возврат DataFrame от pd.read_excel
    mocker.patch("src.utils.pd.read_excel", return_value=mock_df)

    # 3. Вызываем нашу функцию
    result = get_transactions_from_excel(mock_excel_file_path)

    # 4. Проверки
    assert isinstance(result, pd.DataFrame)  # проверяем, что результат — действительно DataFrame
    assert result.iloc[0]["test"] == 1  # проверяем значение из фикстуры mock_df
    pd.read_excel.assert_called_once_with(
        mock_excel_file_path
    )  # проверяем, что pandas вызывался ровно один раз с нашим путем


def test_get_transactions_mock_file_not_found(
    mocker: MockerFixture, mock_excel_file_path: str, mock_df: pd.DataFrame
) -> None:
    """Тест отсутствия файла FileNotFoundError"""

    # 1. Имитируем, что os.path.exists возвращает False
    mocker.patch("os.path.exists", return_value=False)

    # 2. Вызываем нашу функцию
    result = get_transactions_from_excel(mock_excel_file_path)

    # 4. Проверка
    assert result == []  # Проверяем возврат пустого списка


def test_get_transactions_mock_exception(mocker: MockerFixture) -> None:
    """Тест критической ошибки чтения файла"""

    # 1. Имитируем, что файл существует
    mocker.patch("os.path.exists", return_value=True)

    # 2. Имитируем ошибку (Exception) внутри pandas.read_excel
    mocker.patch("pandas.read_excel", side_effect=Exception("Excel read error"))

    # 3. Вызываем нашу функцию
    result = get_transactions_from_excel(mock_excel_file_path)  # type: ignore

    # 4. Проверка
    assert result == []


def test_get_user_settings(mocker: MockerFixture, mock_settings: dict) -> None:
    """Тест успешного чтения настроек из JSON"""
    # мокаем встроенную функцию open и json.load
    mocker.patch("builtins.open", mocker.mock_open(read_data="{}"))
    mocker.patch("json.load", return_value=mock_settings)

    result = get_user_settings()

    assert result == mock_settings
    assert result["user_currencies"] == ["GBP"]


def test_get_user_settings_error(mocker: MockerFixture) -> None:
    """Тест поведения при ошибке (например, FileNotFoundError)"""
    # Имитируем исключение при попытке открыть файл
    mocker.patch("builtins.open", side_effect=FileNotFoundError)

    result = get_user_settings()

    # Проверяем, что вернулись значения по умолчанию
    assert result["user_currencies"] == ["USD", "EUR"]
    assert "AAPL" in result["user_stocks"]


def test_get_date_time(mocker: MockerFixture) -> None:
    """Тест работы функции, возвращающей текущую дату и время"""

    # фиксируем момент времени, который будем имитировать
    fake_now = datetime(2025, 12, 20, 15, 30, 45)

    # патчим метод now
    mock_now = mocker.patch("src.utils.datetime")
    mock_now.now.return_value = fake_now

    # вызываем функцию
    result = get_date_time()

    # проверяем, что строка соответствует нашему формату
    assert result == "2025-12-20 15:30:45"


def test_get_cards_data(cards_data: pd.DataFrame) -> None:
    """Тест корректности расчета трат и кешбэка по разным картам"""
    result = get_cards_data(cards_data)

    # 1. Проверяем количество найденных карт
    assert len(result) == 2

    # 2. Проверяем расчеты для карты *1111 (траты: 1000 + 500 = 1500)
    card1 = next(item for item in result if item["last_digits"] == "1111")
    assert card1["total_spent"] == 1500.0
    assert card1["cashback"] == 15.0

    # 3. Проверяем расчеты для карты *2222 (траты: 2000)
    card2 = next(item for item in result if item["last_digits"] == "2222")
    assert card2["total_spent"] == 2000.0
    assert card2["cashback"] == 20.0


def test_get_cards_data_empty() -> None:
    """Тест работы функции при пустом DataFrame"""
    df = pd.DataFrame(columns=["Номер карты", "Сумма операции"])
    assert get_cards_data(df) == []


def test_get_top_transactions(cards_data: pd.DataFrame) -> None:
    """Тест корректности выбора ТОП-5 транзакций по модулю суммы."""

    result = get_top_transactions(cards_data)

    # 1. Проверяем, что вернулось не более 5 элементов
    assert len(result) <= 5

    # 2. Проверяем порядок (сортировка по модулю)
    assert result[0]["amount"] == 10000.0
    assert result[1]["amount"] == -3000.0
    assert result[2]["amount"] == -2000.0

    # 3. Проверяем форматирование даты (срез [:10])
    assert len(result[0]["date"]) == 10

    # 4. Проверяем работу обработку пустых категорий и описаний
    assert result[0]["category"] == "Без категории"
    assert result[0]["description"] == "Без описания"


def test_get_top_transactions_empty() -> None:
    """Тест работы функции при пустом DataFrame"""
    df = pd.DataFrame(columns=["Дата операции", "Сумма операции", "Категория", "Описание"])
    assert get_top_transactions(df) == []


def test_get_currency_rates(mocker: MockerFixture, mock_apilayer: dict, mock_settings: dict) -> None:
    """Тест успешного получения курсов валют от apilayer"""
    # 1. Мокаем получение пользовательских настроек
    mocker.patch("src.utils.get_user_settings", return_value=mock_settings)

    # 2. Мокаем API-ключ
    mocker.patch("src.utils.api_key", "fake_key")

    # 3. Мокаем requests.get
    mock_response = mocker.Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = mock_apilayer
    mocker.patch("requests.get", return_value=mock_response)

    result = get_currency_rates()

    # Проверки
    assert len(result) == 2
    assert result[0]["currency"] == "USD"
    assert result[0]["rate"] == 100.0
    assert result[1]["currency"] == "EUR"
    assert result[1]["rate"] == 200


def test_get_currency_rates_error(mocker: MockerFixture) -> None:
    """Тест поведения при ошибке получения данных от apilayer"""
    # мокаем ошибку запроса
    mocker.patch("requests.get", side_effect=Exception("Любая ошибка"))

    result = get_currency_rates()

    assert result == []


def test_get_stock_prices(
    mocker: MockerFixture, mock_av_api_aapl: dict, mock_av_api_amzn: dict, mock_settings: dict
) -> None:
    """Тест успешного получения цен для двух акций."""

    # 1. Настраиваем, какие акции хотим получить (AAPL и AMZN)
    mock_settings["user_stocks"] = ["AAPL", "AMZN"]
    mocker.patch("src.utils.get_user_settings", return_value=mock_settings)
    mocker.patch("src.utils.api_key_stock", "mock_key")  # Мокаем API ключ

    # 2. Настраиваем mock для requests.get
    mock_response_aapl = mocker.Mock()
    mock_response_aapl.json.return_value = mock_av_api_aapl
    mock_response_amzn = mocker.Mock()
    mock_response_amzn.json.return_value = mock_av_api_amzn

    mocker.patch("requests.get", side_effect=[mock_response_aapl, mock_response_amzn])

    # 3. Вызываем функцию
    result = get_stock_prices()

    # 4. Проверки
    assert len(result) == 2
    assert result[0]["stock"] == "AAPL"
    assert result[0]["price"] == 260.50
    assert result[1]["stock"] == "AMZN"
    assert result[1]["price"] == 150.00


def test_get_stock_prices_error_handling(
    mocker: MockerFixture, mock_av_api_aapl: dict, mock_av_error_response: dict, mock_settings: dict
) -> None:
    """Тест обработки ошибки для одной акции"""

    # 1. Настраиваем, какие акции хотим получить (AAPL и GOOGL)
    mock_settings["user_stocks"] = ["AAPL", "GOOGL"]  # Одна акция вернет ошибку API
    mocker.patch("src.utils.get_user_settings", return_value=mock_settings)
    mocker.patch("src.utils.api_key_stock", "mock_key")

    # 2. Настраиваем mock: для AAPL — успех, для GOOGL — ошибка
    mock_response_aapl = mocker.Mock()
    mock_response_aapl.json.return_value = mock_av_api_aapl
    mock_response_error = mocker.Mock()
    mock_response_error.json.return_value = mock_av_error_response  # Ответ с ошибкой

    mocker.patch("requests.get", side_effect=[mock_response_aapl, mock_response_error])

    # 3. Вызываем функцию
    result = get_stock_prices()

    # 4. Проверки
    assert len(result) == 1
    assert result[0]["stock"] == "AAPL"
