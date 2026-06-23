import json

from src.services import analyze_cashback_categories, get_phone_numbers_service, search_transactions_service
from src.utils import read_excel_data


class TestServices:
    """Тесты для модуля services.py"""

    def test_analyze_cashback_categories_returns_json(self):
        """Тест: функция возвращает JSON-строку"""
        df = read_excel_data()
        result = analyze_cashback_categories(df, 2021, 12)

        assert isinstance(result, str)
        parsed = json.loads(result)
        assert isinstance(parsed, dict)

    def test_analyze_cashback_categories_valid_data(self):
        """Тест: корректность данных за декабрь 2021"""
        df = read_excel_data()
        result = analyze_cashback_categories(df, 2021, 12)
        parsed = json.loads(result)

        if len(parsed) > 0:
            for category, cashback in parsed.items():
                assert isinstance(category, str)
                assert isinstance(cashback, (int, float))
                assert cashback >= 0

    def test_analyze_cashback_categories_month_with_data(self):
        """Тест: месяц с данными (январь 2020)"""
        df = read_excel_data()
        result = analyze_cashback_categories(df, 2020, 1)
        parsed = json.loads(result)

        assert isinstance(parsed, dict)
        if len(parsed) > 0:
            for category, cashback in parsed.items():
                assert isinstance(category, str)
                assert isinstance(cashback, (int, float))
                assert cashback >= 0

    def test_analyze_cashback_categories_cashback_positive(self):
        """Тест: кешбэк не может быть отрицательным"""
        df = read_excel_data()
        result = analyze_cashback_categories(df, 2021, 12)
        parsed = json.loads(result)

        for cashback in parsed.values():
            assert cashback >= 0

    def test_analyze_cashback_categories_top_3_only(self):
        """Тест: возвращается не больше 3 категорий (по заданию)"""
        df = read_excel_data()
        result = analyze_cashback_categories(df, 2021, 12)
        parsed = json.loads(result)

        assert len(parsed) <= 3

    def test_search_transactions_service_returns_json(self):
        """Тест: поиск транзакций возвращает JSON"""
        df = read_excel_data()
        result = search_transactions_service(df, "колхоз")

        assert isinstance(result, str)
        parsed = json.loads(result)
        assert isinstance(parsed, list)

    def test_search_transactions_service_case_insensitive(self):
        """Тест: поиск регистронезависимый"""
        df = read_excel_data()
        result_lower = search_transactions_service(df, "колхоз")
        result_upper = search_transactions_service(df, "КОЛХОЗ")

        parsed_lower = json.loads(result_lower)
        parsed_upper = json.loads(result_upper)

        assert len(parsed_lower) == len(parsed_upper)

    def test_search_transactions_service_empty_query(self):
        """Тест: пустой запрос возвращает пустой список"""
        df = read_excel_data()
        result = search_transactions_service(df, "")

        parsed = json.loads(result)
        assert parsed == []

    def test_get_phone_numbers_service_returns_json(self):
        """Тест: извлечение телефонов возвращает JSON-массив"""
        df = read_excel_data()
        result = get_phone_numbers_service(df)

        assert isinstance(result, str)
        parsed = json.loads(result)
        assert isinstance(parsed, list)
        # Телефоны могут быть строками
        for phone in parsed:
            assert isinstance(phone, str)
