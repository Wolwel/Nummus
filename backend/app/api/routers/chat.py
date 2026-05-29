from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.core.deps import get_db, get_current_user
from app.models.user import User
from app.models.chat import ChatMessage
# Імпортуємо нашого майбутнього чат-агента
from app.ai.agents import ChatAgent

router = APIRouter()

# Pydantic схеми прямо тут для простоти
class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    reply: str

@router.post("/", response_model=ChatResponse)
def send_message(
    req: ChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Спілкування з AI-коучем із збереженням історії розмови"""
    
    # 1. Зберігаємо повідомлення юзера в БД
    user_msg = ChatMessage(user_id=current_user.id, role="user", content=req.message)
    db.add(user_msg)
    db.commit()

    # 2. Витягуємо останні 10 повідомлень для контексту
    history = db.query(ChatMessage).filter(
        ChatMessage.user_id == current_user.id
    ).order_by(ChatMessage.created_at.desc()).limit(10).all()
    
    # Перевертаємо хронологію (від старішого до нового)
    history.reverse()

    # Форматуємо історію для LangChain
    formatted_history = [{"role": msg.role, "content": msg.content} for msg in history]

    # 3. Викликаємо нашого AI-агента
    agent = ChatAgent()
    ai_reply = agent.chat(user_input=req.message, history=formatted_history)

    # 4. Зберігаємо відповідь AI в БД
    ai_msg = ChatMessage(user_id=current_user.id, role="assistant", content=ai_reply)
    db.add(ai_msg)
    db.commit()

    return {"reply": ai_reply}