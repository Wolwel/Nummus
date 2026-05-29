from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.core.deps import get_db, get_current_user
from app.models.user import User
from app.services.monobank import MonobankService

from datetime import datetime
from app.services.categorization import CategorizationService
from app.models.transaction import Transaction
from app.models.category import Category

router = APIRouter()

# Схема для перевірки, що нам точно передали рядок з токеном
class TokenRequest(BaseModel):
    token: str

@router.post("/token")
def save_monobank_token(
    request: TokenRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Зберігає токен Монобанку для поточного користувача"""
    # Зберігаємо токен у базу (поки що як є, шифрування за стандартом AES-256 [3] прикрутимо пізніше під час рефакторингу)
    current_user.monobank_token_encrypted = request.token
    db.commit()
    
    return {"message": "Токен Монобанку успішно збережено!"}

@router.get("/client-info")
def get_client_info(current_user: User = Depends(get_current_user)):
    """Отримує інфо про клієнта з Монобанку [4]"""
    if not current_user.monobank_token_encrypted:
        raise HTTPException(status_code=400, detail="Токен Монобанку не знайдено")
    
    mono_service = MonobankService(current_user.monobank_token_encrypted)
    return mono_service.get_client_info()

@router.post("/sync")
def sync_transactions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Завантажує транзакції з Монобанку та автоматично їх категоризує"""
    if not current_user.monobank_token_encrypted:
        raise HTTPException(status_code=400, detail="Токен Монобанку не знайдено")

    # 1. Тягнемо сирі транзакції з банку
    mono_service = MonobankService(current_user.monobank_token_encrypted)
    mono_transactions = mono_service.get_transactions() 

    # 2. Підключаємо наш ООП-сервіс для визначення категорій
    cat_service = CategorizationService()
    added_count = 0

    # 3. Обробляємо і зберігаємо
    for tx in mono_transactions:
        # Перевірка на дублікат за monobank_id
        monobank_tx_id = tx.get("id")
        existing = db.query(Transaction).filter(
            Transaction.monobank_id == monobank_tx_id
        ).first()
        
        if existing:
            continue  # Пропускаємо дублікат
        
        # AI-категоризація (поки що базова по MCC кодах)
        cat_name = cat_service.get_category_by_mcc(tx.get("mcc", 0))
        category = db.query(Category).filter(Category.name == cat_name).first()

        # Пакуємо в нашу модель
        new_tx = Transaction(
            user_id=current_user.id,
            monobank_id=monobank_tx_id,  # ✅ ДОДАНО: зберігаємо ID від Монобанку
            amount=tx.get("amount", 0) / 100,  # Монобанк віддає в копійках, робимо гривні
            description=tx.get("description", ""),
            mcc=tx.get("mcc"),  # ✅ ДОДАНО: зберігаємо MCC код
            category_id=category.id if category else None,
            # Монобанк дає час у unix timestamp, конвертуємо в нормальну дату
            date=datetime.fromtimestamp(tx.get("time", 0)) 
        )
        db.add(new_tx)
        added_count += 1

    db.commit()
    return {"message": f"Успішно завантажено та категоризовано {added_count} транзакцій!"}