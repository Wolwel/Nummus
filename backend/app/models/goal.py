from sqlalchemy import Column, Integer, String, Float, Date, DateTime, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

# Імпортуємо базовий клас з нашого налаштування БД
from app.db.base import Base

class FinancialGoal(Base):
    """Модель фінансової цілі користувача"""
    __tablename__ = "goals"

    id = Column(Integer, primary_key=True, index=True)
    # Зовнішній ключ для зв'язку з таблицею користувачів
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    title = Column(String, nullable=False)
    target_amount = Column(Float, nullable=False)
    current_amount = Column(Float, default=0.0)
    deadline = Column(Date, nullable=False)
    
    # Автоматично ставимо час створення цілі
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # ORM-зв'язок для зручного доступу (наприклад, goal.user)
    user = relationship("User", back_populates="goals")