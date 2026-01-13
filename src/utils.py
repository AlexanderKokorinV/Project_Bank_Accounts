import pandas as pd
from typing import List, Dict
import os
from datetime import datetime
import requests
from dotenv import load_dotenv
import json

from pandas.core.interchange.dataframe_protocol import DataFrame

load_dotenv()
api_key = os.getenv("API_KEY") # получение значения переменной окружения API_KEY из .env-файла
api_key_stock = os.getenv("API_KEY_STOCK")

PATH_TO_EXCEL_FILE = os.path.join("data", "operations.xlsx") # путь к excel-файлу с транзакциями
PATH_TO_JSON_FILE = os.path.join("data", "user_settings.json") # путь к JSON-файлу с пользовательскими настройками

def get_transactions_from_excel(path_to_file: str) -> List[Dict]:
    """Функция чтения данных из XLSX-файла"""
    if not os.path.exists(path_to_file):
        print(f"Ошибка: файл не найден по пути {path_to_file}")
        return []
    try:
        df_transactions = pd.read_excel(path_to_file)
    except FileNotFoundError:
        print("Ошибка: файл не найден")
        return []
    except Exception as e:
        print(f"Ошибка при чтении excel: {e}")
        return []
    return df_transactions


def get_user_settings() -> dict:
    """Читает настройки валют и акций из JSON-файла."""
    try:
        with open(PATH_TO_JSON_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except Exception as e:
        print(f"Ошибка чтения настроек: {e}")
        # Значения по умолчанию, если файл не найден
        return {
            "user_currencies": ["USD", "EUR"],
            "user_stocks": ["AAPL", "AMZN", "GOOGL", "MSFT", "TSLA"]
        }


def get_date_time() -> str:
    """Функция получения текущей даты и времени в виде строки"""
    date_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return date_time


def get_cards_data(df_transactions: pd.DataFrame) -> List[Dict]:
    """Группирует данные по номеру карты, считает сумму расходов и кэшбек (1% от суммы расхода)"""
    cards_data = []

    df_clean = df_transactions[df_transactions["Номер карты"].notnull()] # исключаем строки без номера карты

    df_grouped = df_clean.groupby("Номер карты") # группируем по наш DataFrame номеру карты

    for card_number, group in df_grouped:
        total_spent = abs(group[group['Сумма операции'] < 0]['Сумма операции'].sum())  # считаем только расходы (отрицательные суммы)

        cards_data.append({
            "last_digits": str(card_number)[-4:],  # берем последние 4 цифры номера карты
            "total_spent": round(float(total_spent), 2), # округляем до 2х цифр после запятой
            "cashback": round(float(total_spent) / 100, 2)  # считаем кешбэк 1%
        })

    return cards_data


def get_top_transactions(df_transactions: pd.DataFrame) -> List[Dict]:
    """Возвращает 5 самых крупных транзакций по сумме (по модулю)"""
    top_5_transactions = df_transactions.sort_values(
        by="Сумма операции",
        ascending=False,
        key=lambda x: x.abs()
    ).head(5)

    result = []
    for index, row in top_5_transactions.iterrows():
        result.append({
            "date" : str(row["Дата операции"])[:10],
            "amount" : float(row["Сумма операции"]),
            "category" : str(row["Категория"]) if pd.notnull(row["Категория"]) else "Без категории",
            "description" : str(row['Описание']) if pd.notnull(row["Описание"]) else "Без описания"
        }
    )

    return result


def get_currency_rates() -> List[Dict]:
    """Получает курсы USD и EUR от сервиса apilayer и возвращает в формате JSON-шаблона."""
    settings = get_user_settings()
    currencies = ",".join(settings.get("user_currencies", []))

    base_currency = "RUB"

    url = f"https://api.apilayer.com/exchangerates_data/latest?symbols={currencies}&base={base_currency}"

    headers = { # Создание заголовка с токеном доступа API
        "apikey": api_key
    }

    try:
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status() # проверяем, успешно ли прошел запрос

        data = response.json()  # преобразуем JSON-ответ в словарь Python

        rates_list = []

        rates = data.get("rates", {})

        usd_in_rub = rates.get("USD")
        eur_in_rub = rates.get("EUR")

        # проверяем, что значения получены и они не равны 0
        if data.get("success") and usd_in_rub and eur_in_rub:
            usd_rate_to_rub = 1 / usd_in_rub  # инвертируем, чтобы получить RUB за 1 USD
            eur_rate_to_rub = 1 / eur_in_rub  # инвертируем, чтобы получить RUB за 1 EUR

            rates_list.append({
                "currency": "USD",
                "rate": round(usd_rate_to_rub, 2)
            })

            rates_list.append({
                "currency": "EUR",
                "rate": round(eur_rate_to_rub, 2)
            })

        return rates_list

    except Exception as e:
        print(f"Ошибка при получении курсов валют: {e}") # в случае ошибки возвращаем пустой список
        return []



def get_stock_prices() -> List[Dict]:
    """Получает курсы акций через Alpha Vantage API"""
    settings = get_user_settings()
    stocks = settings.get("user_stocks", [])

    stock_prices_list = []

    try:
        for symbol in stocks:
            url = f"https://www.alphavantage.co/query?function=GLOBAL_QUOTE&symbol={symbol}&apikey={api_key_stock}"
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()

            # Проверяем наличие данных в ответе
            quote_data = data.get("Global Quote", {})
            if quote_data and "05. price" in quote_data:
                price = float(quote_data.get("05. price"))
                stock_prices_list.append({
                    "stock": symbol,
                    "price": round(price, 2)
                })
        return stock_prices_list

    except Exception as e:
        print(f"Ошибка при получении акций от Alpha Vantage: {e}")
        return []




