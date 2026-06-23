import logging
import xml.etree.ElementTree as ET

import requests
import yfinance as yf

logger = logging.getLogger(__name__)


def get_currency_rates_real(currencies: list, base: str = "RUB") -> dict:
    """
    Получает курсы валют с сайта ЦБ РФ.
    Возвращает словарь {валюта: курс}
    """
    if not currencies:
        return {}

    # Если запрашивают рубль, возвращаем 1.0
    if "RUB" in currencies:
        currencies.remove("RUB")

    if not currencies:
        return {"RUB": 1.0}

    try:
        # URL для получения курсов на сегодня
        url = "https://www.cbr.ru/scripts/XML_daily.asp"
        response = requests.get(url, timeout=10)
        response.encoding = "windows-1251"  # Важно для правильной кодировки
        response.raise_for_status()

        # Парсим XML
        root = ET.fromstring(response.text)
        rates = {}

        for valute in root.findall("Valute"):
            char_code = valute.find("CharCode").text
            if char_code in currencies:
                value = valute.find("Value").text.replace(",", ".")
                nominal = valute.find("Nominal").text
                # Курс = Value / Nominal
                rate = float(value) / float(nominal)
                rates[char_code] = round(rate, 4)

        # Добавляем RUB, если нужен
        rates["RUB"] = 1.0

        # Проверяем, все ли валюты нашлись
        missing = [c for c in currencies if c not in rates]
        if missing:
            logger.warning(f"Не удалось получить курсы для: {missing}")

        return rates

    except Exception as e:
        logger.error(f"Ошибка получения курсов валют с ЦБ РФ: {e}")
        return {}


def get_stock_prices_real(symbols: list) -> dict:
    """
    Получает реальные цены акций через yfinance.
    Возвращает словарь {символ: цена}
    """
    if not symbols:
        return {}

    try:
        tickers = yf.Tickers(" ".join(symbols))
        prices = {}
        for sym in symbols:
            ticker = tickers.tickers.get(sym)
            if ticker and ticker.info and "regularMarketPrice" in ticker.info:
                prices[sym] = ticker.info["regularMarketPrice"]
            else:
                logger.warning(f"Не удалось получить цену для {sym}, используется заглушка")
                prices[sym] = 100.0
        return prices
    except Exception as e:
        logger.error(f"Ошибка получения цен акций: {e}")
        return {}
