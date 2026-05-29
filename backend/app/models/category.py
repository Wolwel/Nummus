from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship

# 1. Виправили імпорт - додали префікс app.
from app.db.base import Base

class Category(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    
    # Залишаємо твоє поле, воно нам знадобиться!
    mcc_codes = Column(String)

    # 2. Додаємо зворотний зв'язок для таблиці транзакцій
    transactions = relationship("Transaction", back_populates="category")