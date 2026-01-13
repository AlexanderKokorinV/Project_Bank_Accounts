import json
import logging
import os
from datetime import datetime

from src.reports import spending_by_category
from src.services import get_cashback_analysis
from src.utils import PATH_TO_EXCEL_FILE, get_date_time, get_transactions_from_excel
from src.views import processing_home_page

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
log_file_path = os.path.join(BASE_DIR, "mylog.txt")

# Настройка базового логирования
logging.basicConfig(
    level=logging.INFO,  # Уровень логирования (DEBUG, INFO, WARNING, ERROR)
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    filename=log_file_path,  # Имя файла
    filemode="w",  # 'w' - перезаписывать при запуске, 'a' - дописывать в конец
    encoding="utf-8",  # Важно для корректного отображения кириллицы
)

logger = logging.getLogger(__name__)


def main() -> None:
    """Получение результата всех реализованных в проекте функциональностей"""
    logger.info("Запуск банковского приложения")

    # 1. Получаем текущую дату и время для анализа
    # Чтобы полностью проверить работу программы, можно в функцию processing_home_page в качестве current_time
    # ввести вручную дату за 2018-2021 гг, например '31.12.2021' или '19.05.2019'
    current_time = get_date_time()
    dt_obj = datetime.strptime(current_time, "%Y-%m-%d %H:%M:%S")

    print("\nНастройка параметров Главной страницы")
    choose_date_home = input(
        "Введите дату для формирования Главной (например, '19.05.2019' или '31.12.2021'), или нажмите 'Enter'.\n"
        "По умолчанию используется текущая дата и время: "
    )

    current_time = choose_date_home if choose_date_home else current_time

    # 2. Читаем данные из Excel
    df = get_transactions_from_excel(PATH_TO_EXCEL_FILE)
    if df.empty:
        logger.error("Нет данных для обработки. Проверьте файл Excel.")
        return

    # 3. Блок 1. Функционал Страница "Главная" (модуль views)
    print("\nФункционал страницы 'Главная'")
    home_page_data = processing_home_page(current_time)
    print(json.dumps(home_page_data, ensure_ascii=False, indent=4))

    # 4. Блок 2. Функционал сервиса "Выгодные категории повышенного кэшбэка" (модуль services)
    print("\nАнализ выгодных категорий повышенного кэшбэка")

    choose_year = input("Введите год для анализа (например, 2021). По умолчанию — текущий год: ")
    if choose_year.isdigit():
        year_to_analyze = int(choose_year)
    else:
        year_to_analyze = dt_obj.year  # dt_obj создан в начале main из current_time

    choose_month = input("Введите месяц для анализа (1-12). По умолчанию — текущий месяц: ")
    if choose_month.isdigit() and 1 <= int(choose_month) <= 12:
        month_to_analyze = int(choose_month)
    else:
        month_to_analyze = dt_obj.month

    print(f"Запуск анализа за: {month_to_analyze:02d}.{year_to_analyze}")

    # Вызываем функцию анализа
    cashback_res = get_cashback_analysis(PATH_TO_EXCEL_FILE, year_to_analyze, month_to_analyze)
    print(cashback_res)

    # 5. Блок 3. Функционал отчета "Траты по категории" (модуль reports)
    print("\nФормирование отчета 'Траты по категории'")
    choose_category = input(
        """
        Введите категорию для анализа или нажмите 'Enter', по умолчанию - 'Супермаркеты'. 
        Например, можно задать другую категорию, например 'Связь' и т.д.
        > """
    )
    # Если пользователь ничего не ввел, используем значение по умолчанию
    category_to_report = choose_category if choose_category else "Супермаркеты"
    print(f"Выбрана категория: {category_to_report}")

    # --- Ввод даты ---
    choose_date = input(
        """
        Введите дату для анализа трат, например, '31.12.2021' или '19.05.2019'. 
        По умолчанию берется текущая дата и время.
        > """
    )
    # Если пользователь ничего не ввел, используем текущее время
    date_to_report = choose_date if choose_date else current_time
    print(f"Выбрана дата отчета: {date_to_report}")

    spending_report = spending_by_category(df, category_to_report, date_to_report)  # type: ignore

    print(f"Отчет по категории '{category_to_report}' сформирован.")
    print(f"Найдено транзакций: {len(spending_report)}")
    print("Результат сохранен в .json файл в корне проекта.")

    logger.info("Работа программы завершена")


if __name__ == "__main__":
    main()
