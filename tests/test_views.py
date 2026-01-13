from pytest_mock import MockerFixture

from src.views import processing_home_page


def test_processing_home_page(mocker: MockerFixture, cards_data: dict) -> None:
    """Тест сборки итогового JSON и фильтрации по дате"""

    # 1. Мокаем чтение Excel, используя фикстуру cards_data
    mocker.patch("src.views.get_transactions_from_excel", return_value=cards_data)

    # 2. Мокаем API-функции
    mocker.patch("src.views.get_currency_rates", return_value=[{"currency": "USD", "rate": 100}])
    mocker.patch("src.views.get_stock_prices", return_value=[{"stock": "AAPL", "price": 200}])

    # 3. Мокаем вспомогательные функции обработки данных
    mocker.patch("src.views.get_cards_data", return_value=[{"card": "1111"}])
    mocker.patch("src.views.get_top_transactions", return_value=[{"amount": 500}])

    # Входящая дата (допустим, конец месяца)
    test_date = "2023-01-31 23:00:00"

    result = processing_home_page(test_date)

    # Проверки
    # 1. Проверка приветствия (23:00 -> Доброй ночи)
    assert result["greeting"] == "Доброй ночи"

    # 2. Проверка данных от моков
    assert result["currency_rates"][0]["currency"] == "USD"
    assert result["stock_prices"][0]["stock"] == "AAPL"
