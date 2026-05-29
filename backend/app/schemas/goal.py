from pydantic import BaseModel
from datetime import date
from typing import Optional

class GoalCreate(BaseModel):
    """Схема для валідації даних при створенні нової цілі"""
    title: str
    target_amount: float
    current_amount: float = 0.0
    deadline: date

class GoalResponse(GoalCreate):
    """Схема для форматування відповіді від API (повертаємо ціль з БД)"""
    id: int
    user_id: int

    class Config:
        # Цей конфіг дозволяє Pydantic читати дані напряму з об'єктів SQLAlchemy
        from_attributes = True