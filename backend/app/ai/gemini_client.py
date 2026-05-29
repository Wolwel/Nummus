import os
from google import genai
from google.genai import types
from dotenv import load_dotenv

# Завантажуємо змінні середовища з файлу .env
from app.db.session import SessionLocal
from app.models.transaction import Transaction

load_dotenv()

def get_db_transactions() -> str:
    db = SessionLocal()
    try:
        transactions = db.query(Transaction).order_by(Transaction.id.desc()).limit(10).all()

        if not transactions:
            return "Немає транзакцій для аналізу."
        
        results = "Останні реальні транзакції з БД:\n"
        for t in transactions:
            # Якщо сума в копійках, поділимо на 100
            amount_uah = t.amount / 100 if abs(t.amount) > 1000 else t.amount
            # Замінили t.category на t.mcc
            results += f"- Дата: {t.date}, Опис: {t.description}, Сума: {amount_uah} грн (MCC: {t.mcc})\n"
        return results
    except Exception as e:
        return f"Помилка доступу до бази: {e}"
    finally:
        # Дуже важливе правило архітектури: завжди закриваємо з'єднання!
        db.close()

class GeminiClient:
    """Клас для взаємодії з Google Gemini API через новий SDK google-genai"""
    
    def __init__(self):
        # Витягуємо ключ з нашого .env файлу
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("Помилка: GEMINI_API_KEY не знайдено у файлі .env")
        
        # Ініціалізуємо клієнт з новим SDK
        self.client = genai.Client(api_key=api_key)
        # Використовуємо актуальну швидку модель
        self.model_name = "gemini-2.5-flash" 

    def ask_with_tools(self, prompt: str) -> str:
        """Тестовий метод для перевірки зв'язку з ШІ"""
        try:
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    tools=[get_db_transactions],
                    temperature=0.7,
                )
            )
            return response.text
        except Exception as e:
            return f"Помилка при запиті до Gemini: {e}"

# Для швидкого тестування цього файлу напряму:
if __name__ == "__main__":
    ai = GeminiClient()
    answer = ai.ask_with_tools("Проаналізуй мої витрати за останній місяць. На що я витратив найбільше і чи є якісь дивні покупки??")
    print("Відповідь Gemini:", answer)