import json
import logging

import pandas as pd  # type: ignore

from src.utils import get_transactions_from_excel

# Настройка логирования
logger = logging.getLogger(__name__)


def get_cashback_analysis(PATH_TO_EXCEL_FILE: str, year: int, month: int) -> str:
    """
    Получает данные через get_transactions_from_excel и анализирует потенциальный кешбэк (5%) по категориям
    за указанный месяц/год
    """
    logger.info(f"Запуск анализа кешбэка за {month}/{year}")

    # 1. Получаем данные с помощью функции get_transactions_from_excel
    logger.info(f"Попытка чтения файла: {PATH_TO_EXCEL_FILE}")
    df_transactions = get_transactions_from_excel(PATH_TO_EXCEL_FILE)

    if df_transactions.empty:
        logger.warning("Передан пустой DataFrame")
        return json.dumps({}, ensure_ascii=False)

    try:
        # 2. Подготовка дат
        df_transactions["Дата операции"] = pd.to_datetime(df_transactions["Дата операции"], dayfirst=True)

        # 3. Фильтруем по году, месяцу и берем только расходы (отрицательные суммы)
        filtered_df = df_transactions[
            (df_transactions["Дата операции"].dt.year == year)
            & (df_transactions["Дата операции"].dt.month == month)
            & (df_transactions["Сумма операции"] < 0)
        ].copy()

        if filtered_df.empty:
            logger.info("Транзакции за указанный период не найдены")
            return json.dumps({}, ensure_ascii=False)

        # 4. Добавляем заполнение пустых категорий
        filtered_df["Категория"] = filtered_df["Категория"].fillna("Без категории")

        # 5. Группируем по категориям, считаем сумму, берем по модулю и считаем 5%, округляем до целого
        analysis = (filtered_df.groupby("Категория")["Сумма операции"].sum().abs() * 0.05).round(0)

        # 6. Сортируем для удобства: самые выгодные сверху
        result_dict = analysis.sort_values(ascending=False).to_dict()

        logger.info("Анализ успешно завершен")
        return json.dumps(result_dict, ensure_ascii=False, indent=4)

    except Exception as e:
        logger.error(f"Ошибка при анализе кешбэка: {e}")
        return json.dumps({"error": "internal_error"}, ensure_ascii=False)
