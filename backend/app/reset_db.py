from db.session import engine
from db.base import Base

# Імпортуємо всі моделі, щоб SQLAlchemy знала, які таблиці створювати
from models.user import User
from models.transaction import Transaction
from models.category import Category

# Видаляємо старі таблиці і створюємо нові з правильною структурою
Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)
print("✅ База успішно перестворена з новою структурою!")
