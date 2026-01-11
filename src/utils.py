import pandas as pd
from typing import List, Dict
import os
from datetime import datetime

from pandas.core.interchange.dataframe_protocol import DataFrame

PATH_TO_EXCEL_FILE = os.path.join("data", "operations.xlsx")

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



def get_date_time() -> str:
    """Функция получения текущей даты и времени в виде строки"""
    date_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return date_time


def get_total_spent(df_transactions: pd.DataFrame) -> float:
    """Функция для подсчета общей суммы расходов"""
    df_transactions_by_cards = df_transactions.groupby("Номер карты")
    total_spent = df_transactions_by_cards["Сумма платежа"].sum()
#    for transaction in transactions_list:
#        dt_transaction =
    return total_spent

def get_last_digits(df_transactions: pd.DataFrame) -> List[Dict]:
    """Группирует данные по номеру карты, считает сумму расходов и кэшбек"""
    df_last_digits = df_transactions.




total = get_total_spent(get_transactions_from_excel(PATH_TO_EXCEL_FILE))
print(total)










