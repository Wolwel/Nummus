from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.deps import get_db, get_current_user
from app.models.user import User
from app.models.transaction import Transaction
from app.models.category import Category

router = APIRouter()

@router.get("/")
def get_transactions(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    # Твій ідеальний код для отримання списку
    transactions = db.query(Transaction).filter(Transaction.user_id == current_user.id).all()
    return transactions

@router.patch("/{transaction_id}/category")
def update_transaction_category(
    transaction_id: int, 
    new_category_id: int, 
    db: Session = Depends(get_db), 
    current_user: User = Depends(get_current_user)
):
    # Логіка оновлення категорії в базі
    transaction = db.query(Transaction).filter(
        Transaction.id == transaction_id,
        Transaction.user_id == current_user.id
    ).first()

    if not transaction:
        raise HTTPException(status_code=404, detail="Транзакцію не знайдено")

    category = db.query(Category).filter(Category.id == new_category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="Категорію не знайдено")

    transaction.category_id = new_category_id
    db.commit()
    
    return {"message": "Категорію успішно оновлено!", "transaction_id": transaction_id}