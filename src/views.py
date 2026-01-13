import logging
from datetime import datetime

import pandas as pd

from src.utils import (PATH_TO_EXCEL_FILE, get_cards_data, get_currency_rates, get_stock_prices, get_top_transactions,
                       get_transactions_from_excel)

# Настройка логера для текущего модуля
logger = logging.getLogger(__name__)


def processing_home_page(date_str: str) -> dict:
    """Функция, принимающая на вход строку с датой и временем в формате YYYY-MM-DD HH:MM:SS
    и возвращающая JSON-ответ согласно ТЗ"""

    logger.info(f"Начало формирования главной страницы для даты: {date_str}")

    # 1. Определяем приветствие
    try:
        dt_obj = datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S")
    except ValueError:
        dt_obj = datetime.strptime(
            date_str, "%d.%m.%Y"
        )  # если дата приходит как "25.05.2019", используем формат "%d.%m.%Y"

    hour = dt_obj.hour
    if 5 <= hour < 12:
        greeting = "Доброе утро"
    elif 12 <= hour < 17:
        greeting = "Добрый день"
    elif 17 <= hour < 23:
        greeting = "Добрый вечер"
    else:
        greeting = "Доброй ночи"

    # 2. Получаем данные (DataFrame) из XLSX-файла
    df = get_transactions_from_excel(PATH_TO_EXCEL_FILE)

    if not df.empty:
        # Конвертируем колонку с датами в формат datetime
        logger.info(f"Загружено {len(df)} транзакций для фильтрации")
        df["Дата операции"] = pd.to_datetime(df["Дата операции"], dayfirst=True)

        # Конец — входящая дата (dt_obj)
        # Начало — 1-е число того же месяца и года
        start_date = dt_obj.replace(day=1, hour=0, minute=0, second=0)

        # ФИЛЬТРУЕМ: только транзакции внутри этого месяца до текущего момента
        df = df[(df["Дата операции"] >= start_date) & (df["Дата операции"] <= dt_obj)]

        logger.info(f"Данные отфильтрованы. Период: {start_date} - {dt_obj}.")

    # 3. Формируем словарь, используя функции из модуля utils
    logger.info("Сборка итогового словаря ответа")
    response_dict = {
        "greeting": greeting,
        "cards": get_cards_data(df),
        "top_transactions": get_top_transactions(df),
        "currency_rates": get_currency_rates(),  # Используем актуальные данные
        "stock_prices": get_stock_prices(),  # Используем актуальные данные
    }

    logger.info("Главная страница успешно сформирована")
    return response_dict
