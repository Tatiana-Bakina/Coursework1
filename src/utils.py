import pandas as pd


def read_excel_data(file_path: str = "data/operations.xlsx") -> pd.DataFrame:
    """Читает Excel-файл с транзакциями"""
    df = pd.read_excel(file_path, sheet_name="Отчет по операциям")

    # Преобразуем дату операции в datetime
    df["Дата операции"] = pd.to_datetime(df["Дата операции"], format="%d.%m.%Y %H:%M:%S")

    return df


def filter_by_date_range(df: pd.DataFrame, target_date: str) -> pd.DataFrame:
    """
    Фильтрует данные с начала месяца по указанную дату
    target_date: строка в формате "YYYY-MM-DD HH:MM:SS"
    """
    target_dt = pd.to_datetime(target_date)

    # Начало месяца
    start_of_month = target_dt.replace(day=1, hour=0, minute=0, second=0)

    # Фильтруем
    mask = (df["Дата операции"] >= start_of_month) & (df["Дата операции"] <= target_dt)

    return df[mask].copy()


def get_card_info(df: pd.DataFrame) -> list:
    """
    Возвращает информацию по каждой карте:
    - последние 4 цифры
    - общая сумма расходов (отрицательные суммы)
    - кешбэк (1 рубль на каждые 100 рублей расходов)
    """
    # Только успешные операции и только расходы (сумма < 0)
    expenses = df[(df["Статус"] == "OK") & (df["Сумма операции"] < 0)].copy()

    if expenses.empty:
        return []

    # Группируем по карте (Номер карты)
    # Заменяем пустые значения на "Наличные/переводы"
    expenses["Номер карты"] = expenses["Номер карты"].fillna("Без карты")

    card_stats = (
        expenses.groupby("Номер карты").agg(total_spent=("Сумма операции", lambda x: abs(x.sum()))).reset_index()
    )

    result = []
    for _, row in card_stats.iterrows():
        card_num = str(row["Номер карты"]).strip()
        # Берём последние 4 цифры, если есть
        if card_num != "Без карты" and len(card_num) >= 4:
            last_digits = card_num[-4:]
        else:
            last_digits = "0000"

        total_spent = round(row["total_spent"], 2)
        cashback = round(total_spent / 100, 2)  # 1 рубль на каждые 100

        result.append({"last_digits": last_digits, "total_spent": total_spent, "cashback": cashback})

    return result


def get_top_transactions(df: pd.DataFrame) -> list:
    """Возвращает топ-5 транзакций по абсолютной сумме платежа"""
    # Берём успешные операции
    valid = df[df["Статус"] == "OK"].copy()

    if valid.empty:
        return []

    # Сортируем по абсолютной сумме платежа
    valid["abs_amount"] = valid["Сумма платежа"].abs()
    top = valid.nlargest(5, "abs_amount")

    result = []
    for _, row in top.iterrows():
        # Форматируем дату
        date_obj = row["Дата операции"]
        if isinstance(date_obj, pd.Timestamp):
            date_str = date_obj.strftime("%d.%m.%Y")
        else:
            date_str = str(date_obj)[:10]

        result.append(
            {
                "date": date_str,
                "amount": round(row["Сумма платежа"], 2),
                "category": row["Категория"] if pd.notna(row["Категория"]) else "Без категории",
                "description": str(row["Описание"])[:100] if pd.notna(row["Описание"]) else "",
            }
        )

    return result


def get_total_expenses_income(df: pd.DataFrame) -> dict:
    """
    Возвращает общие расходы и поступления за период
    """
    # Только успешные операции
    valid = df[df["Статус"] == "OK"].copy()

    expenses = valid[valid["Сумма операции"] < 0]["Сумма операции"].sum()
    income = valid[valid["Сумма операции"] > 0]["Сумма операции"].sum()

    return {"total_expenses": round(abs(expenses), 2), "total_income": round(income, 2)}


def get_top_categories(df: pd.DataFrame, top_n: int = 7) -> list:
    """
    Возвращает топ-N категорий расходов с группировкой "Остальное"
    Отдельно выделяет "Переводы" и "Наличные"
    """
    # Только расходы, успешные, положительная сумма операции (расход отрицательный)
    expenses = df[(df["Статус"] == "OK") & (df["Сумма операции"] < 0)].copy()
    if expenses.empty:
        return []

    # Суммируем по категориям (по абсолютному значению)
    cat_sum = expenses.groupby("Категория")["Сумма операции"].apply(lambda x: abs(x.sum())).reset_index()
    cat_sum.columns = ["category", "amount"]

    # Сортируем
    cat_sum = cat_sum.sort_values("amount", ascending=False)

    # Отделяем Переводы и Наличные (если есть)
    transfers = cat_sum[cat_sum["category"] == "Переводы"]
    cash = cat_sum[cat_sum["category"] == "Наличные"]
    others = cat_sum[~cat_sum["category"].isin(["Переводы", "Наличные"])]

    # Берём топ top_n из остальных
    top = others.head(top_n)
    remaining = others.iloc[top_n:]

    # Формируем результат
    result = []

    # Сначала Переводы и Наличные (если есть)
    for _, row in transfers.iterrows():
        result.append({"category": row["category"], "amount": round(row["amount"], 2)})
    for _, row in cash.iterrows():
        result.append({"category": row["category"], "amount": round(row["amount"], 2)})

    # Потом топ категории
    for _, row in top.iterrows():
        result.append({"category": row["category"], "amount": round(row["amount"], 2)})

    # Группа "Остальное"
    if not remaining.empty:
        other_sum = remaining["amount"].sum()
        result.append({"category": "Остальное", "amount": round(other_sum, 2)})

    return result


def search_transactions(df: pd.DataFrame, query: str) -> list:
    """
    Поиск транзакций по описанию (подстрока, регистронезависимо)
    Возвращает список словарей с информацией
    """
    if not query:
        return []

    # Копируем, чтобы не менять оригинал
    df_copy = df.copy()
    df_copy["Описание"] = df_copy["Описание"].fillna("").astype(str)

    # Поиск по подстроке (регистронезависимый)
    mask = df_copy["Описание"].str.lower().str.contains(query.lower(), na=False)
    found = df_copy[mask]

    result = []
    for _, row in found.iterrows():
        result.append(
            {
                "date": row["Дата операции"].strftime("%d.%m.%Y") if pd.notna(row["Дата операции"]) else "",
                "amount": round(row["Сумма операции"], 2),
                "category": row["Категория"] if pd.notna(row["Категория"]) else "",
                "description": row["Описание"][:200],
            }
        )

    return result


def extract_phone_numbers(df: pd.DataFrame) -> list:
    """
    Извлекает номера телефонов из описания транзакций
    Поддерживает форматы: +7 (900) 000-00-00, 89000000000, 8-900-000-00-00 и т.п.
    Возвращает список найденных номеров (без дубликатов)
    """
    import re

    # Регулярное выражение для российских номеров
    # Маска: +7 или 8, затем цифры и разделители, всего 11 цифр
    pattern = r"(?:\+7|8)[\s\-\(\)]*(\d[\s\-\(\)]*){10}"

    phones = set()
    df_copy = df.copy()
    df_copy["Описание"] = df_copy["Описание"].fillna("").astype(str)

    for desc in df_copy["Описание"]:
        matches = re.findall(pattern, desc)
        for match in matches:
            # Очищаем от нецифр и приводим к единому формату
            digits = re.sub(r"\D", "", match)
            if len(digits) == 10:
                full_number = "8" + digits
                phones.add(full_number)
            elif len(digits) == 11:
                phones.add(digits)

    return sorted(list(phones))
