from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

from app.core.deps import get_db, get_current_user
from app.models.user import User
from app.models.goal import FinancialGoal
from app.schemas.goal import GoalCreate, GoalResponse

from datetime import date
import math
from fastapi import HTTPException
from app.ai.agents import GoalTrackerAgent, AnalyzerAgent

router = APIRouter()

@router.post("/", response_model=GoalResponse)
def create_goal(
    goal_in: GoalCreate, 
    db: Session = Depends(get_db), 
    current_user: User = Depends(get_current_user)
):
    """Створює нову фінансову ціль для поточного користувача"""
    new_goal = FinancialGoal(
        title=goal_in.title,
        target_amount=goal_in.target_amount,
        current_amount=goal_in.current_amount,
        deadline=goal_in.deadline,
        user_id=current_user.id  # Завжди беремо ID з токена!
    )
    db.add(new_goal)
    db.commit()
    db.refresh(new_goal)
    return new_goal

@router.get("/", response_model=List[GoalResponse])
def get_goals(
    db: Session = Depends(get_db), 
    current_user: User = Depends(get_current_user)
):
    """Отримує всі цілі авторизованого користувача"""
    goals = db.query(FinancialGoal).filter(FinancialGoal.user_id == current_user.id).all()
    return goals

@router.get("/{goal_id}/analyze")
def analyze_goal(
    goal_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """AI-аналіз конкретної цілі та генерація порад від Мотиватора"""
    
    # 1. Знаходимо ціль у БД (тільки ту, що належить поточному юзеру!)
    goal = db.query(FinancialGoal).filter(
        FinancialGoal.id == goal_id,
        FinancialGoal.user_id == current_user.id
    ).first()

    if not goal:
        raise HTTPException(status_code=404, detail="Ціль не знайдена")

    # 2. Вираховуємо, скільки місяців залишилося до дедлайну
    days_left = (goal.deadline - date.today()).days
    months_left = math.ceil(days_left / 30) if days_left > 0 else 1

    # 3. Беремо дохід юзера з БД (або ставимо 25000 за замовчуванням, якщо він ще не вказав)
    income = current_user.monthly_income or 25000.0

    # 4. Викликаємо нашого Аналітика для отримання звіту по транзакціях 
    # (Для MVP поки просимо згенерувати базовий звіт, пізніше підключимо сюди реальні транзакції з БД)
    analyzer = AnalyzerAgent()
    report = analyzer.analyze("Зроби короткий аналіз моїх останніх витрат з бази даних.")

    # 5. Запускаємо Мотиватора (Goal Tracker Agent)
    tracker = GoalTrackerAgent()
    ai_advice = tracker.track_goal(
        income=income,
        goal_name=goal.title,
        target_amount=goal.target_amount,
        current_amount=goal.current_amount,
        months_left=months_left,
        analyzer_report=report
    )

    # Віддаємо готову AI-пораду на фронтенд
    return {"goal_id": goal.id, "ai_advice": ai_advice}