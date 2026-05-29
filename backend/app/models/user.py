from sqlalchemy import Column, Integer, String, Float, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.db.base import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    monobank_token_encrypted = Column(String, nullable=True)

    # 1. Нові поля зі специфікації для Мотиватора
    monthly_income = Column(Float, nullable=True) 
    savings_goal_percent = Column(Float, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # 2. Зв'язок з цілями, яку ми щойно створили
    goals = relationship("FinancialGoal", back_populates="user")
    
    # 3. Зв'язок з транзакціями (щоб можна було дістати всі витрати юзера)
    transactions = relationship("Transaction", back_populates="user")