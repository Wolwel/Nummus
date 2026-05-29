import time
from datetime import datetime, timedelta
import requests

class MonobankService:
    def __init__(self, api_token: str):

        self.token = api_token
        self.base_url = "https://api.monobank.ua"

    def get_client_info(self):
        headers = {"X-Token": self.token}
        response = requests.get(f"{self.base_url}/personal/client-info", headers=headers)
        return response.json()

    def get_transactions(self, account="0", days_window=30, shift_days=0):
        """Отримує транзакції за останні days_window днів"""
        to_time = int(datetime.now().timestamp())  # До поточного моменту
        from_time = int((datetime.now() - timedelta(days=days_window)).timestamp())

        url = f"{self.base_url}/personal/statement/{account}/{from_time}/{to_time}"
        headers = {"X-Token": self.token}

        response = requests.get(url, headers=headers)

        if response.status_code == 200:
            return response.json()
        
        return []
