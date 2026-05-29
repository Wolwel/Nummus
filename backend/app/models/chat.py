from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from app.db.base import Base

class ChatMessage(Base):
    """Модель для збереження історії розмови з AI коучем"""
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Роль: 'user' (людина) або 'assistant' (AI)
    role = Column(String, nullable=False) 
    content = Column(Text, nullable=False)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Зв'язок з користувачем
    user = relationship("User", backref="chat_messages")