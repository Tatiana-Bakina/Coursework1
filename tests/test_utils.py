import pandas as pd

from src.utils import filter_by_date_range, get_card_info, get_top_transactions, read_excel_data


class TestUtils:
    """Тесты для утилит"""

    def test_read_excel_data(self):
        """Тест чтения Excel-файла"""
        df = read_excel_data()

        # Проверяем, что данные загрузились
        assert df is not None
        assert len(df) > 0
        assert "Дата операции" in df.columns
        assert "Сумма операции" in df.columns
        assert "Категория" in df.columns

    def test_filter_by_date_range(self):
        """Тест фильтрации по диапазону дат"""
        df = read_excel_data()

        # Фильтруем до 20.12.2021
        filtered = filter_by_date_range(df, "2021-12-20 23:59:59")

        # Проверяем, что все даты в диапазоне
        max_date = filtered["Дата операции"].max()
        assert max_date <= pd.to_datetime("2021-12-20 23:59:59")

        # Проверяем, что есть данные за декабрь 2021
        assert len(filtered) > 0

    def test_get_card_info(self):
        """Тест получения информации по картам"""
        df = read_excel_data()
        filtered = filter_by_date_range(df, "2021-12-31 23:59:59")
        cards = get_card_info(filtered)

        # Проверяем структуру
        assert isinstance(cards, list)
        if len(cards) > 0:
            card = cards[0]
            assert "last_digits" in card
            assert "total_spent" in card
            assert "cashback" in card
            assert isinstance(card["total_spent"], float)
            assert isinstance(card["cashback"], float)

    def test_get_top_transactions(self):
        """Тест получения топ-5 транзакций"""
        df = read_excel_data()
        filtered = filter_by_date_range(df, "2021-12-31 23:59:59")
        top = get_top_transactions(filtered)

        # Должно быть не больше 5 транзакций
        assert len(top) <= 5

        if len(top) > 0:
            transaction = top[0]
            assert "date" in transaction
            assert "amount" in transaction
            assert "category" in transaction
            assert "description" in transaction
