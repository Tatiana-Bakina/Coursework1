import json

import pandas as pd

from src.utils import extract_phone_numbers, search_transactions


def analyze_cashback_categories(transactions_df: pd.DataFrame, year: int, month: int) -> str:
    """
    Анализирует, сколько кешбэка можно заработать по категориям в указанном месяце
    Возвращает JSON-строку
    """
    transactions_df["Дата операции"] = pd.to_datetime(transactions_df["Дата операции"])

    mask = (
        (transactions_df["Дата операции"].dt.year == year)
        & (transactions_df["Дата операции"].dt.month == month)
        & (transactions_df["Статус"] == "OK")
        & (transactions_df["Сумма операции"] < 0)
    )

    filtered = transactions_df[mask].copy()

    if filtered.empty:
        return json.dumps({}, ensure_ascii=False, indent=2)

    filtered["cashback_amount"] = filtered["Сумма операции"].abs() / 100
    cashback_by_category = filtered.groupby("Категория")["cashback_amount"].sum().round(2)
    top_categories = cashback_by_category.nlargest(3)
    result = top_categories.to_dict()

    return json.dumps(result, ensure_ascii=False, indent=2)


def search_transactions_service(df: pd.DataFrame, query: str) -> str:
    """
    Сервис поиска транзакций по описанию
    Возвращает JSON-строку
    """
    results = search_transactions(df, query)
    return json.dumps(results, ensure_ascii=False, indent=2, default=str)


def get_phone_numbers_service(df: pd.DataFrame) -> str:
    """
    Сервис извлечения номеров телефонов из описаний
    Возвращает JSON-строку со списком номеров
    """
    phones = extract_phone_numbers(df)
    return json.dumps(phones, ensure_ascii=False, indent=2)
