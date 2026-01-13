import json
import logging
from datetime import datetime
from functools import wraps
from typing import Any, Callable, Optional

import pandas as pd  # type: ignore

# Настройка логирования
logger = logging.getLogger(__name__)


def report_to_file(filename: Optional[str] = None) -> None:
    """Декоратор для записи результата отчета в файл."""

    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            result = func(*args, **kwargs)

            # Определяем имя файла, если filename не передан (None), генерируем имя по умолчанию
            current_time = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = filename if filename else f"report_{func.__name__}_{current_time}.json"

            try:
                # Преобразуем DataFrame в JSON-формат для записи
                if isinstance(result, pd.DataFrame):
                    data_to_save = result.to_dict(orient="records")
                else:
                    data_to_save = result

                with open(output_file, "w", encoding="utf-8") as f:
                    json.dump(data_to_save, f, ensure_ascii=False, indent=4, default=str)
                logger.info(f"Отчет сохранен в файл: {output_file}")
            except Exception as e:
                logger.error(f"Ошибка при сохранении отчета в файл: {e}")

            return result

        return wrapper

    # Позволяет использовать декоратор как @report_to_file так и @report_to_file(filename="...")
    if callable(filename):
        target_func = filename
        filename = None  # сбрасываем, чтобы сработало имя по умолчанию
        return decorator(target_func)  # type: ignore
    return decorator  # type: ignore


@report_to_file  # type: ignore
def spending_by_category(transactions: pd.DataFrame, category: str, date: Optional[str] = None) -> pd.DataFrame:
    """
    Возвращает траты по заданной категории за последние три месяца от указанной даты
    """
    logger.info(f"Формирование отчета по категории: {category}")

    if transactions.empty:
        return pd.DataFrame()

    # 1. Определяем конечную дату
    if date:
        end_date = pd.to_datetime(date, dayfirst=True)
    else:
        end_date = pd.to_datetime(datetime.now())

    # 2. Определяем начальную дату (минус 3 месяца)
    start_date = end_date - pd.DateOffset(months=3)

    # 3. Фильтруем данные
    transactions["Дата операции"] = pd.to_datetime(transactions["Дата операции"], dayfirst=True)

    filtered_df = transactions[
        (transactions["Категория"] == category)
        & (transactions["Дата операции"] <= end_date)
        & (transactions["Дата операции"] >= start_date)
    ]

    return filtered_df
