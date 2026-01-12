from src.utils import get_transactions_from_excel, get_date_time, PATH_TO_EXCEL_FILE
from src.views import processing_home_page
from src.services import get_cashback_analysis
from src.reports import spending_by_category

import json
import pandas as pd
import logging
from datetime import datetime


# Настройка базового логирования
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def main():
    """Получение результата всех реализованных в проекте функциональностей"""
    logger.info("Запуск банковского приложения")

    # 1. Получаем текущую дату и время для анализа
    # Чтобы полностью проверить работу программы, можно в функцию processing_home_page в качестве current_time
    # ввести вручную дату за 2018-2021 гг, например 31.12.2021 или 19.05.2019
    current_time = get_date_time()
    dt_obj = datetime.strptime(current_time, "%Y-%m-%d %H:%M:%S")

    # 2. Читаем все данные из Excel
    df = get_transactions_from_excel(PATH_TO_EXCEL_FILE)
    if df.empty:
        logger.error("Нет данных для обработки. Проверьте файл Excel.")
        return

    # 3. Блок 1. Функционал Страница "Главная" (модуль views)
    print("\nФункционал страницы 'Главная'")
    home_page_data = processing_home_page(current_time)
    print(json.dumps(home_page_data, ensure_ascii=False, indent=4))

    # 4. Блок 2. Функционал сервиса "Выгодные категории повышенного кэшбэка" (модуль services)
    # Считаем за месяц и год, взятые из текущей даты
    print(f"\nАнализ выгодных категорий повышенного кэшбэка ({dt_obj.month}/{dt_obj.year})")
    cashback_res = get_cashback_analysis(PATH_TO_EXCEL_FILE, dt_obj.year, dt_obj.month)
    print(cashback_res)

    # 5. Блок 3. Функционал отчета "Траты по категории" (модуль reports)
    # Вызываем отчет, который автоматически сохранится в файл благодаря декоратору
    print("\nФормирование отчета 'Траты по категории'")
    category_to_report = "Супермаркеты" # для примера можно задать другие категории, например "Связь" и т.д.
    spending_report = spending_by_category(df, category_to_report, current_time)

    print(f"Отчет по категории '{category_to_report}' сформирован.")
    print(f"Найдено транзакций: {len(spending_report)}")
    print("Результат сохранен в .json файл в корне проекта.")

    logger.info("Работа программы завершена")


if __name__ == "__main__":
    main()