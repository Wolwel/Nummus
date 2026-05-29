# Структура коду Nummus: Аналіз ООП компонентів

## Огляд структури проєкту

```
backend/app/
├── 📁 api/routers/           # HTTP API слой (Presentation Layer)
│   ├── auth.py              # Автентифікація та авторизація  
│   ├── monobank.py          # Інтеграція з Monobank API
│   └── transactions.py      # Управління транзакціями
├── 📁 core/                 # Ядро системи (Core Layer)
│   ├── config.py           # Конфігурація додатку (Settings класс)
│   ├── security.py         # Функції безпеки (JWT, hashing)
│   └── deps.py             # Dependency Injection (DI контейнер)
├── 📁 db/                   # Data Access Layer
│   ├── base.py             # SQLAlchemy Base та імпорти моделей
│   ├── session.py          # Фабрика сесій БД
│   └── init_db.py          # Ініціалізація схеми БД
├── 📁 models/               # Domain Models (ORM Entity Layer)
│   ├── user.py             # Сутність користувача
│   ├── transaction.py      # Сутність банківської операції
│   └── category.py         # Сутність категорії витрат
├── 📁 schemas/              # Data Transfer Objects (Validation Layer)
│   └── auth.py             # Pydantic схеми для автентифікації
├── 📁 services/             # Business Logic Layer (Service Layer)
│   ├── monobank.py         # Сервіс інтеграції з Monobank API
│   └── categorization.py   # Сервіс автоматичної категоризації
└── main.py                  # Application Entry Point
```

---

## Детальний аналіз ООП компонентів

### 🔧 1. **Core Layer — Ядро системи**

#### **`core/config.py` — Клас конфігурації**
```python
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    """Конфігурація додатку через Pydantic"""
    PROJECT_NAME: str = "Nummus API"
    DATABASE_URL: str
    SECRET_KEY: str = "super-secret-key-for-dev"
    
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

# Singleton instance
settings = Settings()
```

**ООП принципи:**
- ✅ **Наслідування**: `Settings` ← `BaseSettings` (Pydantic)
- ✅ **Інкапсуляція**: конфігурація захищена в класі з типізацією
- ✅ **Singleton Pattern**: глобальний об'єкт `settings`
- ✅ **DRY принцип**: автоматичний парсинг .env файлу

#### **`core/security.py` — Модуль безпеки**
```python
from passlib.context import CryptContext
from jose import JWTError, jwt

# Інкапсуляція контексту хешування
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Константи конфігурації
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24  # 24 години

def get_password_hash(password: str) -> str:
    """Абстракція операції хешування пароля"""
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Абстракція операції перевірки пароля"""
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(data: dict):
    """Абстракція створення JWT токена"""
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt
```

**ООП принципи:**
- ✅ **Абстракція**: складні криптографічні операції приховані за простими функціями
- ✅ **Інкапсуляція**: `pwd_context` — приватний об'єкт модуля
- ✅ **Single Responsibility**: кожна функція відповідає за одну операцію безпеки

#### **`core/deps.py` — Dependency Injection Container**
```python
from typing import Generator
from fastapi import Depends, HTTPException, status
from jose import JWTError, jwt
from sqlalchemy.orm import Session

def get_db() -> Generator:
    """Factory для створення сесії БД (Factory Pattern)"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_current_user(token: str = Depends(oauth2_scheme), 
                    db: Session = Depends(get_db)) -> User:
    """Factory для отримання поточного користувача"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials"
    )
    
    try:
        # Декодування JWT токена
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    # Пошук користувача в БД
    user = db.query(User).filter(User.email == username).first()
    if user is None:
        raise credentials_exception
    return user
```

**ООП принципи:**
- ✅ **Factory Pattern**: функції створюють об'єкти на вимогу
- ✅ **Dependency Inversion Principle**: високорівневі модулі залежать від абстракцій
- ✅ **Composition over Inheritance**: використання композиції замість наслідування

---

### 🗄️ 2. **Models Layer — Domain Entities (ORM)**

#### **`models/user.py` — Сутність користувача**
```python
from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from app.db.base import Base

class User(Base):
    """
    Доменна модель користувача системи
    Наслідує SQLAlchemy declarative base для ORM функціональності
    """
    __tablename__ = "users"

    # Первинний ключ з автоінкрементом
    id = Column(Integer, primary_key=True, index=True)
    
    # Email з обмеженнями унікальності та індексацією
    email = Column(String, unique=True, index=True, nullable=False)
    
    # Хеш пароля (НЕ чистий пароль!) — інкапсуляція безпеки
    password_hash = Column(String, nullable=False)
    
    # Зашифрований токен Monobank (планується AES-256)
    monobank_token_encrypted = Column(String, nullable=True)
    
    # Relationship до транзакцій (One-to-Many)
    transactions = relationship("Transaction", back_populates="user")
```

**ООП принципи:**
- ✅ **Наслідування**: `User` ← `Base` (SQLAlchemy declarative_base)
- ✅ **Інкапсуляція**: внутрішня структура БД прихована за об'єктним інтерфейсом
- ✅ **Абстракція**: SQLAlchemy абстрагує SQL запити за OO API
- ✅ **Association**: зв'язок з Transaction через relationship

#### **`models/transaction.py` — Сутність транзакції**
```python
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.db.base import Base

class Transaction(Base):
    """
    Доменна модель банківської транзакції
    Центральна сутність для фінансових операцій
    """
    __tablename__ = 'transactions'

    id = Column(Integer, primary_key=True, index=True)
    
    # Foreign Key до таблиці users (Many-to-One relationship)
    user_id = Column(Integer, ForeignKey("users.id"))
    
    # Унікальний ID транзакції в Monobank (для дедуплікації)
    monobank_id = Column(String, unique=True, index=True, nullable=True) 
    
    # Сума операції (у копійках → конвертується у гривні)
    amount = Column(Float, nullable=False)
    
    # Опис операції від банку
    description = Column(String, nullable=True)
    
    # MCC код для автоматичної категоризації
    mcc = Column(Integer, nullable=True)
    
    # Дата та час операції
    date = Column(DateTime, nullable=False)
    
    # Foreign Key до категорії (Many-to-One)
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=True)
    
    # Relationships (зворотні зв'язки)
    user = relationship("User", back_populates="transactions")
    category = relationship("Category", back_populates="transactions")
```

**ООП принципи:**
- ✅ **Наслідування**: успадковує `Base`
- ✅ **Нормалізація**: правильні Foreign Key зв'язки
- ✅ **Індексація**: оптимізація через `index=True`
- ✅ **Referential Integrity**: зв'язки через ForeignKey

#### **`models/category.py` — Сутність категорії**
```python
from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from app.db.base import Base

class Category(Base):
    """Довідник категорій для класифікації витрат"""
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, index=True)
    
    # Назва категорії (унікальна)
    name = Column(String, unique=True, index=True)
    
    # JSON масив MCC кодів для цієї категорії
    mcc_codes = Column(String)
    
    # Зворотний зв'язок до транзакцій
    transactions = relationship("Transaction", back_populates="category")
```

---

### ⚙️ 3. **Services Layer — Business Logic**

#### **`services/monobank.py` — Сервіс інтеграції**
```python
import requests
from typing import Dict, List

class MonobankService:
    """
    Сервіс для взаємодії з Monobank API
    Інкапсулює логіку авторизації та отримання даних
    """
    
    def __init__(self, api_token: str):
        """Конструктор з впровадженням токена"""
        self.token = api_token
        self.base_url = "https://api.monobank.ua"
    
    def get_client_info(self) -> Dict:
        """
        Отримує інформацію про клієнта та його рахунки
        Абстрагує HTTP деталі за простим методом
        """
        headers = {"X-Token": self.token}
        response = requests.get(f"{self.base_url}/personal/client-info", headers=headers)
        
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"Monobank API error: {response.status_code}")
    
    def get_transactions(self, account: str = "0", 
                        days_window: int = 30, 
                        shift_days: int = 60) -> List[Dict]:
        """
        Отримує список транзакцій за період
        Параметри: рахунок, вікно днів, зміщення від поточної дати
        """
        from_timestamp = int((datetime.now() - timedelta(days=days_window + shift_days)).timestamp())
        to_timestamp = int((datetime.now() - timedelta(days=shift_days)).timestamp())
        
        headers = {"X-Token": self.token}
        url = f"{self.base_url}/personal/statement/{account}/{from_timestamp}/{to_timestamp}"
        
        response = requests.get(url, headers=headers)
        return response.json() if response.status_code == 200 else []
```

**ООП принципи:**
- ✅ **Інкапсуляція**: API токен та base_url приховані всередині класу
- ✅ **Абстракція**: складні HTTP запити абстраговані за простими методами
- ✅ **Single Responsibility**: клас відповідає лише за Monobank інтеграцію
- ✅ **Dependency Injection**: токен передається через конструктор

#### **`services/categorization.py` — Сервіс категоризації**
```python
from typing import Dict, List

# Словник MCC кодів для категоризації
MCC_MAPPING = {
    "Продукти та супермаркети": [5411, 5499, 5422, 5451],
    "Ресторани та кафе": [5812, 5814, 5813],
    "Транспорт": [4111, 4112, 4121, 4131, 5542, 5172],
    "Паливо": [5541, 5542],
    "Медицина": [8011, 8021, 8031, 8041, 8062, 8099],
    # ... інші категорії
}

class CategorizationService:
    """
    Сервіс для автоматичної категоризації транзакцій
    Демонструє ООП підхід до бізнес-логіки
    """
    
    def __init__(self, mcc_mapping: Dict[str, List[int]] = None):
        """
        Конструктор з опціональним mapping
        Дозволяє Dependency Injection для тестування
        """
        self.mcc_mapping = mcc_mapping or MCC_MAPPING
    
    def get_category_by_mcc(self, mcc: int) -> str:
        """
        Визначає категорію за MCC кодом
        Повертає "Інше" якщо код не знайдено
        """
        for category_name, codes in self.mcc_mapping.items():
            if mcc in codes:
                return category_name
        return "Інше"
    
    def categorize_transactions(self, transactions: List[Dict]) -> List[Dict]:
        """
        Масова категоризація списку транзакцій
        Додає поле 'category' до кожної транзакції
        """
        for transaction in transactions:
            mcc = transaction.get("mcc", 0)
            transaction["category"] = self.get_category_by_mcc(mcc)
        return transactions
```

**ООП принципи:**
- ✅ **Інкапсуляція**: MCC mapping захищений всередині класу
- ✅ **Dependency Injection**: можна передати власний mapping
- ✅ **Open/Closed Principle**: відкритий для розширення (новий mapping), закритий для модифікації
- ✅ **Single Responsibility**: відповідає лише за категоризацію

---

### 🌐 4. **API Layer — HTTP Endpoints**

#### **`api/routers/auth.py` — Роутер автентифікації**
```python
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from fastapi.security import OAuth2PasswordRequestForm

router = APIRouter()

@router.post("/register")
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """
    Реєстрація нового користувача
    DI: автоматичне впровадження сесії БД
    """
    # Перевірка на дублікат email
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Створення користувача з хешуванням пароля
    hashed_password = get_password_hash(user_data.password)
    db_user = User(email=user_data.email, password_hash=hashed_password)
    
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    return {"message": "User registered successfully"}

@router.post("/login", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), 
          db: Session = Depends(get_db)):
    """
    Автентифікація користувача з поверненням JWT токена
    """
    # Пошук користувача за email
    user = db.query(User).filter(User.email == form_data.username).first()
    
    # Валідація паролю
    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    # Створення JWT токена
    access_token = create_access_token(data={"sub": user.email})
    return {"access_token": access_token, "token_type": "bearer"}
```

**ООП принципи:**
- ✅ **Dependency Injection**: автоматичне впровадження `db` та `form_data`
- ✅ **Single Responsibility**: роутер відповідає лише за HTTP обробку
- ✅ **Separation of Concerns**: бізнес-логіка винесена в сервіси безпеки
- ✅ **Composition**: використання композиції функцій замість наслідування

#### **`api/routers/monobank.py` — Роутер Monobank інтеграції**
```python
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.services.monobank import MonobankService
from app.services.categorization import CategorizationService

router = APIRouter()

@router.get("/client-info")
def get_client_info(current_user: User = Depends(get_current_user)):
    """Отримання інформації про клієнта Monobank"""
    if not current_user.monobank_token_encrypted:
        raise HTTPException(status_code=400, detail="Monobank token not set")
    
    # Створення сервісу з токеном користувача
    mono_service = MonobankService(current_user.monobank_token_encrypted)
    return mono_service.get_client_info()

@router.post("/sync")  
def sync_transactions(current_user: User = Depends(get_current_user),
                     db: Session = Depends(get_db)):
    """Синхронізація транзакцій з Monobank"""
    # Композиція сервісів
    mono_service = MonobankService(current_user.monobank_token_encrypted)
    cat_service = CategorizationService()
    
    # Отримання транзакцій від API
    raw_transactions = mono_service.get_transactions()
    
    # Категоризація транзакцій
    categorized_transactions = cat_service.categorize_transactions(raw_transactions)
    
    # Збереження в БД
    saved_count = 0
    for tx_data in categorized_transactions:
        # Перевірка на дублікат
        existing = db.query(Transaction).filter(
            Transaction.monobank_id == tx_data["id"]
        ).first()
        
        if not existing:
            # Створення нової транзакції
            transaction = Transaction(
                user_id=current_user.id,
                monobank_id=tx_data["id"],
                amount=tx_data["amount"] / 100,  # копійки → гривні
                description=tx_data["description"],
                mcc=tx_data.get("mcc"),
                date=datetime.fromtimestamp(tx_data["time"])
            )
            db.add(transaction)
            saved_count += 1
    
    db.commit()
    return {"message": f"Синхронізовано {saved_count} нових транзакцій"}
```

**ООП принципи:**
- ✅ **Service Composition**: композиція MonobankService + CategorizationService
- ✅ **Dependency Injection**: впровадження current_user та db
- ✅ **Single Responsibility**: роутер координує сервіси, але не містить бізнес-логіку
- ✅ **Open/Closed Principle**: легко додати нові сервіси без зміни роутера

---

### 📝 5. **Schemas Layer — Data Validation**

#### **`schemas/auth.py` — Pydantic схеми**
```python
from pydantic import BaseModel, EmailStr

class UserCreate(BaseModel):
    """
    Схема для валідації даних при реєстрації користувача
    Наслідує BaseModel для автоматичної валідації
    """
    email: EmailStr  # Автоматична валідація email формату
    password: str    # Мінімальна валідація рядка

class Token(BaseModel):
    """
    Схема для серіалізації JWT токена
    Гарантує правильну структуру відповіді API
    """
    access_token: str
    token_type: str

class UserResponse(BaseModel):
    """
    Схема для серіалізації користувача у відповідях
    Приховує чутливі дані (пароль, токени)
    """
    id: int
    email: str
    
    class Config:
        from_attributes = True  # Підтримка SQLAlchemy моделей
```

**ООП принципи:**
- ✅ **Наслідування**: всі схеми наслідують `BaseModel`
- ✅ **Interface Segregation**: окремі схеми для різних операцій
- ✅ **Encapsulation**: схема приховує внутрішні деталі валідації
- ✅ **Polymorphism**: всі схеми мають однаковий інтерфейс серіалізації

---

## Загальні ООП патерни в проєкті

### **1. Layered Architecture Pattern**
```
API Layer (Routers)
    ↓ uses
Service Layer (Business Logic)  
    ↓ uses
Data Layer (ORM Models)
    ↓ uses  
Database (PostgreSQL)
```

### **2. Dependency Injection Pattern**
- Всі залежності впроваджуються через `Depends()`
- Легке тестування через mock об'єкти
- Інверсія управління (IoC)

### **3. Service Layer Pattern** 
- Бізнес-логіка винесена в окремі класи-сервіси
- Роутери стають тонкими координаторами
- Повторне використання логіки

### **4. Active Record Pattern (ORM)**
- Моделі інкапсулюють і дані, і поведінку
- Автоматичні зв'язки через relationships
- Абстракція SQL за об'єктним API

---

## Висновки щодо ООП

Проєкт Nummus демонструє **зрілий ООП підхід**:

✅ **Всі 4 принципи ООП реалізовані:**
- **Інкапсуляція**: приватні поля, методи класів
- **Наслідування**: ORM моделі, Pydantic схеми  
- **Поліморфізм**: уніфіковані інтерфейси
- **Абстракція**: складні операції приховані за простими методами

✅ **SOLID принципи дотримано:**
- Кожен клас має одну відповідальність
- Система відкрита для розширення
- Залежності інвертовані через DI

✅ **Сучасні паттерни проектування:**
- Service Layer, Dependency Injection, Factory Pattern
- Layered Architecture для розділення турботи

Архітектура забезпечує **легку підтримку**, **тестування** та **масштабування**.