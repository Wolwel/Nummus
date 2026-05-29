MCC_MAPPING = {
    "Продукти": [5411, 5499],
    "Кафе та ресторани": [5812, 5814],
    "Транспорт": [4121, 4111],
    "Здоров'я": [5912, 8011],
    "Розваги": [5735, 7999]
}

class CategorizationService:
    """Сервіс для категоризації транзакцій (Демонстрація ООП)"""
    
    def __init__(self, mcc_mapping: dict = None):
        # Інкапсулюємо словник всередині об'єкта. 
        # Якщо при створенні об'єкта нічого не передали, беремо дефолтний MCC_MAPPING
        self.mcc_mapping = mcc_mapping or MCC_MAPPING

    def get_category_by_mcc(self, mcc: int) -> str:
        """Шукає назву категорії за MCC кодом"""
        for category_name, codes in self.mcc_mapping.items():
            if mcc in codes:
                return category_name
        return "Інше"  # Категорія за замовчуванням, якщо код не знайдено