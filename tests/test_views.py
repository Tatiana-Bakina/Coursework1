import json
from datetime import datetime

from src.views import get_greeting, main_view


class TestViews:
    """Тесты для модуля views.py"""

    def test_get_greeting_morning(self):
        """Тест приветствия: утро (06:00 - 11:59)"""
        morning_time = datetime(2024, 1, 15, 8, 30, 0)
        assert get_greeting(morning_time) == "Доброе утро"

    def test_get_greeting_afternoon(self):
        """Тест приветствия: день (12:00 - 17:59)"""
        afternoon_time = datetime(2024, 1, 15, 14, 30, 0)
        assert get_greeting(afternoon_time) == "Добрый день"

    def test_get_greeting_evening(self):
        """Тест приветствия: вечер (18:00 - 22:59)"""
        evening_time = datetime(2024, 1, 15, 20, 30, 0)
        assert get_greeting(evening_time) == "Добрый вечер"

    def test_get_greeting_night(self):
        """Тест приветствия: ночь (23:00 - 05:59)"""
        night_time = datetime(2024, 1, 15, 2, 30, 0)
        assert get_greeting(night_time) == "Доброй ночи"

    def test_main_view_structure(self):
        """Тест структуры главной функции"""
        result = main_view("2021-12-31 18:00:00")

        # Проверяем наличие всех обязательных ключей
        assert "greeting" in result
        assert "cards" in result
        assert "top_transactions" in result
        assert "currency_rates" in result
        assert "stock_prices" in result
        assert "finances" in result
        assert "top_categories" in result

        # Проверяем типы
        assert isinstance(result["greeting"], str)
        assert isinstance(result["cards"], list)
        assert isinstance(result["top_transactions"], list)
        assert isinstance(result["currency_rates"], list)
        assert isinstance(result["stock_prices"], list)
        assert isinstance(result["finances"], dict)
        assert isinstance(result["top_categories"], list)

    def test_main_view_top_transactions_count(self):
        """Тест: топ-транзакций ровно 5 (или меньше, если данных мало)"""
        result = main_view("2021-12-31 18:00:00")
        top_transactions = result["top_transactions"]

        # Не больше 5
        assert len(top_transactions) <= 5

    def test_main_view_finances(self):
        """Тест: блок finances содержит расходы и доходы"""
        result = main_view("2021-12-31 18:00:00")
        finances = result["finances"]

        assert "total_expenses" in finances
        assert "total_income" in finances
        assert isinstance(finances["total_expenses"], float)
        assert isinstance(finances["total_income"], float)
        assert finances["total_expenses"] >= 0

    def test_main_view_top_categories(self):
        """Тест: топ-категории содержит категории и суммы"""
        result = main_view("2021-12-31 18:00:00")
        categories = result["top_categories"]

        if len(categories) > 0:
            for item in categories:
                assert "category" in item
                assert "amount" in item
                assert isinstance(item["category"], str)
                assert isinstance(item["amount"], float)
                assert item["amount"] >= 0

    def test_main_view_json_serializable(self):
        """Тест: результат можно сериализовать в JSON"""
        result = main_view("2021-12-31 18:00:00")
        # Пытаемся сериализовать
        json_str = json.dumps(result, ensure_ascii=False, default=str)
        assert isinstance(json_str, str)
        assert len(json_str) > 0
