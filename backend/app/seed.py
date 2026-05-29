from db.session import SessionLocal, engine
from db.base import Base
from models.category import Category
from models.transaction import Transaction
from models.user import User

# 1. Створюємо нові таблиці в БД (якщо їх ще немає)
Base.metadata.create_all(bind=engine)

db = SessionLocal()

# 2. Перевіряємо, чи порожня таблиця, і додаємо категорії
if db.query(Category).count() == 0:
    categories = [
        Category(name="Продукти", mcc_codes="5411, 5499"),
        Category(name="Кафе та ресторани", mcc_codes="5812, 5814"),
        Category(name="Транспорт", mcc_codes="4121, 4111"),
        Category(name="Здоров'я", mcc_codes="5912, 8011"),
        Category(name="Розваги", mcc_codes="5735, 7999"),
        Category(name="Інше", mcc_codes="")
    ]
    db.add_all(categories)
    db.commit()
    print("✅ Категорії успішно додані в базу!")
else:
    print("ℹ️ Категорії вже існують.")