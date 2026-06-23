from datetime import datetime, timedelta
from functools import wraps
from typing import Optional

import pandas as pd


def report_decorator(filename: Optional[str] = None):
    """
    Декоратор для функций-отчётов.
    Сохраняет результат в файл.
    """

    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Выполняем функцию
            result = func(*args, **kwargs)

            # Определяем имя файла
            if filename is None:
                # Генерируем имя по умолчанию
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                output_filename = f"report_{func.__name__}_{timestamp}.csv"
            else:
                output_filename = filename

            # Сохраняем результат
            if isinstance(result, pd.DataFrame):
                result.to_csv(output_filename, index=False, encoding="utf-8")
            else:
                # Если результат не DataFrame, сохраняем как JSON
                import json

                output_filename = output_filename.replace(".csv", ".json")
                with open(output_filename, "w", encoding="utf-8") as f:
                    json.dump(result, f, ensure_ascii=False, indent=2)

            print(f"Отчёт сохранён в {output_filename}")
            return result

        return wrapper

    return decorator


@report_decorator()  # имя файла будет сгенерировано автоматически
def spending_by_category(transactions: pd.DataFrame, category: str, date: Optional[str] = None) -> pd.DataFrame:
    """
    Возвращает траты по заданной категории за последние 3 месяца

    transactions: датафрейм с транзакциями
    category: название категории
    date: опциональная дата (если не указана, берётся текущая)
    """
    # Определяем конечную дату
    if date is None:
        end_date = datetime.now()
    else:
        end_date = pd.to_datetime(date)

    # Начальная дата: 3 месяца назад
    start_date = end_date - timedelta(days=90)

    # Копируем и фильтруем
    df = transactions.copy()
    df["Дата операции"] = pd.to_datetime(df["Дата операции"])

    # Фильтр по датам и категории
    mask = (
        (df["Дата операции"] >= start_date)
        & (df["Дата операции"] <= end_date)
        & (df["Категория"] == category)
        & (df["Статус"] == "OK")
        & (df["Сумма операции"] < 0)
    )  # только расходы

    result = df[mask].copy()

    # Выбираем нужные колонки
    if not result.empty:
        result = result[["Дата операции", "Сумма операции", "Описание", "Категория"]]
        result = result.sort_values("Дата операции", ascending=False)

    return result
