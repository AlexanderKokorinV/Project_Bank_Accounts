import json
from utils import get_transactions_from_excel, get_date_time, PATH_TO_EXCEL_FILE
from datetime import datetime

def processing_home_page(current_date_time: str):
    """Функция, принимающая на вход строку с датой и временем в формате YYYY-MM-DD HH:MM:SS
        и возвращающая JSON-ответ согласно ТЗ"""
    if not isinstance(current_date_time, str):
        return json.dumps({"error": "Передана не строка"}, ensure_ascii=False)
    try:
        date_time_obj = datetime.strptime(current_date_time, "%d-%m-%Y %H:%M:%S")
        hour = date_time_obj.hour
    except ValueError:
        return json.dumps({"error": "Неверный формат даты"}, ensure_ascii=False)

    if 5 <= hour < 12:
        greatings = "Доброе утро"
    elif 12 <= hour < 17:
        greatings = "Добрый день"
    elif 17 <= hour < 23:
        greatings = "Добрый вечер"
    else:
        greatings = "Доброй ночи"

    # 2. Получаем данные из XLSX-файла
    transactions = get_transactions_from_excel(PATH_TO_EXCEL_FILE)

    total_spent = get_total_spent
    cash_back = get_cash_back
    top_transactions = get_top_transactions

    #2. Формируем словарь (структуру будущего JSON-ответа)
    response_dict = {
  "greeting": greatings,
  "cards": [
    {
      "last_digits": "5814",
      "total_spent": total_spent,
      "cashback": cash_back
    },
    {
      "last_digits": "7512",
      "total_spent": 7.94,
      "cashback": 0.08
    }
  ],
  "top_transactions": [
    {
      "date": "21.12.2021",
      "amount": 1198.23,
      "category": "Переводы",
      "description": "Перевод Кредитная карта. ТП 10.2 RUR"
    },
    {
      "date": "20.12.2021",
      "amount": 829.00,
      "category": "Супермаркеты",
      "description": "Лента"
    },
    {
      "date": "20.12.2021",
      "amount": 421.00,
      "category": "Различные товары",
      "description": "Ozon.ru"
    },
    {
      "date": "16.12.2021",
      "amount": -14216.42,
      "category": "ЖКХ",
      "description": "ЖКУ Квартира"
    },
    {
      "date": "16.12.2021",
      "amount": 453.00,
      "category": "Бонусы",
      "description": "Кешбэк за обычные покупки"
    }
  ],
  "currency_rates": [
    {
      "currency": "USD",
      "rate": 73.21
    },
    {
      "currency": "EUR",
      "rate": 87.08
    }
  ],
  "stock_prices": [
    {
      "stock": "AAPL",
      "price": 150.12
    },
    {
      "stock": "AMZN",
      "price": 3173.18
    },
    {
      "stock": "GOOGL",
      "price": 2742.39
    },
    {
      "stock": "MSFT",
      "price": 296.71
    },
    {
      "stock": "TSLA",
      "price": 1007.08
    }
  ]
}