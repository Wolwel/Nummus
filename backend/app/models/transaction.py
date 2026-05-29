from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Float
from sqlalchemy.orm import relationship
from app.db.base import Base

class Transaction(Base):
    __tablename__ = 'transactions'

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    
    monobank_id = Column(String, unique=True, index=True, nullable=True) 
    
    amount = Column(Float, nullable=False)
    description = Column(String, nullable=True)
    mcc = Column(Integer, nullable=True)
    date = Column(DateTime, nullable=False)
    
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=True)

    user = relationship("User", back_populates="transactions")
    category = relationship("Category", back_populates="transactions")