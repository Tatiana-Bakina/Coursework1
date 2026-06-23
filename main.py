from src.views import main_view
from src.services import analyze_cashback_categories, search_transactions_service, get_phone_numbers_service
from src.reports import spending_by_category
from src.utils import read_excel_data
import json
from datetime import datetime


def main():
    print("=== Курсовая работа ===\n")

    # Для демонстрации используем дату из файла (декабрь 2021)
    demo_date = "2021-12-31 18:00:00"
    print(f"Демонстрационная дата: {demo_date}\n")

    # 1. views.py (главная JSON)
    print("1. Главная страница (views.main_view):")
    result = main_view(demo_date)
    print(json.dumps(result, ensure_ascii=False, indent=2)[:1000] + "...\n")

    # 2. services.py – кешбэк
    print("2. Кешбэк по категориям (services.analyze_cashback_categories):")
    df = read_excel_data()
    cashback = analyze_cashback_categories(df, 2021, 12)
    print(cashback, "\n")

    # 3. Поиск транзакций
    print("3. Поиск транзакций по слову 'колхоз':")
    search_result = search_transactions_service(df, "колхоз")
    print(search_result[:500], "...\n")

    # 4. Номера телефонов
    print("4. Извлечение номеров телефонов из описаний:")
    phones = get_phone_numbers_service(df)
    print(phones, "\n")

    # 5. Отчёт по категории
    print("5. Отчёт по категории 'Супермаркеты' за 3 месяца:")
    report = spending_by_category(df, "Супермаркеты", "2021-12-31")
    if not report.empty:
        print(f"Найдено {len(report)} транзакций, сумма: {report['Сумма операции'].abs().sum():.2f} руб.")
    else:
        print("Нет данных")

    print("\n✅ Всё работает!")


if __name__ == "__main__":
    main()
