from app.db.session import engine
from app.db.base import Base

# Всі наші моделі:
from app.models.user import User 
from app.models.transaction import Transaction
from app.models.goal import FinancialGoal
from app.models.category import Category
from app.models.chat import ChatMessage

def init_db():
    print("⏳ Створення таблиць у базі даних...")
    Base.metadata.create_all(bind=engine)
    print("✅ Таблиці успішно створені")

if __name__ == "__main__":
    init_db()