import json
import logging
from datetime import datetime
from pathlib import Path

from src.api_client import get_currency_rates_real, get_stock_prices_real
from src.utils import (
    filter_by_date_range,
    get_card_info,
    get_top_categories,
    get_top_transactions,
    get_total_expenses_income,
    read_excel_data,
)

logger = logging.getLogger(__name__)


def get_greeting(current_time: datetime) -> str:
    hour = current_time.hour
    if 6 <= hour < 12:
        return "Доброе утро"
    elif 12 <= hour < 18:
        return "Добрый день"
    elif 18 <= hour < 23:
        return "Добрый вечер"
    else:
        return "Доброй ночи"


def main_view(date_time_str: str) -> dict:
    """
    Главная функция, возвращающая JSON для веб-страницы
    """
    current_time = datetime.strptime(date_time_str, "%Y-%m-%d %H:%M:%S")
    df = read_excel_data()
    filtered_df = filter_by_date_range(df, date_time_str)

    greeting = get_greeting(current_time)
    cards = get_card_info(filtered_df)
    top_transactions = get_top_transactions(filtered_df)[:5]
    finances = get_total_expenses_income(filtered_df)
    top_categories = get_top_categories(filtered_df, top_n=7)

    # Загружаем настройки
    settings_path = Path("user_settings.json")
    if settings_path.exists():
        with open(settings_path, "r", encoding="utf-8") as f:
            settings = json.load(f)
    else:
        settings = {"user_currencies": ["USD", "EUR"], "user_stocks": ["AAPL", "AMZN", "GOOGL", "MSFT", "TSLA"]}

    # Получаем реальные курсы валют (с fallback на заглушки)
    currencies = settings.get("user_currencies", ["USD", "EUR"])
    base = settings.get("base_currency", "RUB")
    rates = get_currency_rates_real(currencies, base)
    if not rates:
        # fallback
        rates = {c: 90.0 for c in currencies}
    currency_rates = [{"currency": curr, "rate": round(rate, 2)} for curr, rate in rates.items()]

    # Цены акций
    stocks = settings.get("user_stocks", [])
    stock_dict = get_stock_prices_real(stocks)
    if not stock_dict:
        # fallback
        stock_dict = {s: 100.0 for s in stocks}
    stock_prices = [{"stock": sym, "price": round(price, 2)} for sym, price in stock_dict.items()]

    return {
        "greeting": greeting,
        "cards": cards,
        "top_transactions": top_transactions,
        "finances": finances,  # расходы и поступления
        "top_categories": top_categories,  # топ-7 + остальное
        "currency_rates": currency_rates,
        "stock_prices": stock_prices,
    }
