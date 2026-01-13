import pandas as pd  # type: ignore
import pytest


@pytest.fixture
def mock_excel_file_path() -> str:
    """Фикстура, предоставляющая фиктивный путь к excel-файлу."""
    return "src.utils.pd.read_excel"


@pytest.fixture
def mock_df() -> pd.DataFrame:
    """Фикстура, предоставляющая DataFrame от pd.read_excel"""
    return pd.DataFrame({"test": [1, 2, 3]})


@pytest.fixture
def mock_settings() -> dict:
    """Фикстура, предоставляющая настройки пользователя из файла user_settings.json"""
    return {"user_currencies": ["GBP"], "user_stocks": ["NVDA"]}


@pytest.fixture
def cards_data() -> pd.DataFrame:
    """Фикстура, предоставляющая тестовые данные для функции get_cards_data"""
    data = {
        "Номер карты": ["*1111", "*1111", "*2222", None, "*1111", None, None],
        "Сумма операции": [
            -1000.0,  # Расход по карте 1
            -500.0,  # Расход по карте 1, без категории и описания
            -2000.0,  # Расход по карте 2
            -3000.0,  # Транзакция без карты
            10000.0,  # Пополнение по карте 1, без категории и описания
            100.0,  # Транзакция без карты, категории и описания
            200.0,  # Транзакция без карты, категории и описания
        ],
        "Дата операции": [
            "01.01.2023",
            "02.01.2023",
            "03.01.2023",
            "04.01.2023",
            "05.01.2023",
            "06.01.2023",
            "07.01.2023",
        ],
        "Категория": ["Супермаркеты", None, "Фастфуд", "ЖКХ", None, None, None],
        "Описание": ["Магнит", None, "Бургер Кинг", "Квартплата", None, None, None],
    }
    return pd.DataFrame(data)


@pytest.fixture
def mock_apilayer() -> dict:
    """Фикстура, предоставляющая mock-ответ от сервиса apilayer"""
    return {
        "success": True,
        "rates": {"USD": 0.01, "EUR": 0.005},  # 1 / 0.01 = 100 рублей за доллар  # 1 / 0.02 = 200 рублей за евро
    }


@pytest.fixture
def mock_av_api_aapl() -> dict:
    """Фикстура, предоставляющая успешный ответ от Alpha Vantage API для курса акций AAPL"""
    return {"Global Quote": {"01. symbol": "AAPL", "05. price": "260.5000"}}


@pytest.fixture
def mock_av_api_amzn() -> dict:
    """Фикстура, предоставляющая успешный ответ от Alpha Vantage API для курса акций AMZN"""
    return {"Global Quote": {"01. symbol": "AMZN", "05. price": "150.0000"}}


@pytest.fixture
def mock_av_error_response() -> dict:
    """Фикстура ответа API при ошибке"""
    return {"Error Message": "Error Message"}


@pytest.fixture
def target_date() -> dict:
    """Фикстура, возвращающая год и месяц, которые точно есть в cards_data"""
    return {"year": 2023, "month": 1}


@pytest.fixture
def sample_transactions_df() -> pd.DataFrame:
    """Фикстура с данными для проверки периода в 3 месяца (от 31.12.2021)."""
    data = {
        "Дата операции": [
            "31.12.2021 12:00:00",  # Входит
            "15.11.2021 10:00:00",  # Входит
            "01.10.2021 09:00:00",  # Входит
            "30.09.2021 12:00:00",  # Входит
            "25.08.2021 15:00:00",  # Не входит (слишком рано)
            "10.01.2022 11:00:00",  # Не входит (за пределами даты отчета)
        ],
        "Сумма операции": [-100.0, -200.0, -300.0, -400.0, -500.0, -600.0],
        "Категория": ["Супермаркеты"] * 6,  # дублируем в соответствии с кол-вом строк с датами
        "Номер карты": ["*1111"] * 6,  # дублируем в соответствии с кол-вом строк с датами
        "Описание": ["Покупка"] * 6,  # дублируем в соответствии с кол-вом строк с датами
    }
    return pd.DataFrame(data)
