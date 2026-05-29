# Архітектурний опис системи Nummus: ООП підхід

## Загальна концепція

**Nummus** — це система управління особистими фінансами (Personal Finance Management), побудована на принципах **об'єктно-орієнтованого програмування** з використанням сучасного Python-стека (FastAPI + SQLAlchemy + Pydantic).

Система розроблена з акцентом на **модульність**, **розширюваність** та **чистоту архітектури** через застосування ООП принципів та патернів проектування.

---

## Архітектурні рівні

### 1. **Presentation Layer (API Layer)**
```
FastAPI Router Classes → HTTP Endpoints
├── AuthRouter          (/api/auth/*)
├── MonobankRouter      (/api/monobank/*)
└── TransactionRouter   (/api/transactions/*)
```

**ООП принципи:**
- **Модульність**: кожен роутер — окремий модуль з власною відповідальністю
- **Dependency Injection**: автоматичне впровадження залежностей через `Depends()`

### 2. **Business Logic Layer (Service Layer)**
```
Service Classes → Бізнес-логіка
├── MonobankService      (інтеграція з API банку)
├── CategorizationService (класифікація транзакцій)
└── [Planned] AIService  (інтелектуальний аналіз)
```

**ООП принципи:**
- **Інкапсуляція**: бізнес-правила захищені всередині класів
- **Single Responsibility Principle**: кожен сервіс має одну відповідальність
- **Composition**: сервіси композуються в роутерах

### 3. **Data Access Layer (ORM Layer)**
```
SQLAlchemy Models → Сутності предметної області
├── User             (користувач системи)
├── Transaction      (банківська операція)
└── Category         (категорія витрат)
```

**ООП принципи:**
- **Inheritance**: всі моделі наслідують `Base` (declarative_base)
- **Encapsulation**: структура БД інкапсульована в класах
- **Polymorphism**: уніфікований інтерфейс для роботи з різними сутностями

### 4. **Validation Layer (Schema Layer)**
```
Pydantic Classes → Валідація даних
├── UserCreate       (валідація при реєстрації)
├── Token           (структура JWT відповіді)
└── TransactionResponse (серіалізація транзакцій)
```

**ООП принципи:**
- **Inheritance**: наслідування від `BaseModel`
- **Interface Segregation**: окремі схеми для різних операцій

---

## Ключові ООП патерни в системі

### 1. **Service Layer Pattern**
Винесення бізнес-логіки в окремі класи-сервіси:

```python
class MonobankService:
    def __init__(self, api_token: str):
        self.token = api_token
        self.base_url = "https://api.monobank.ua"
    
    def get_client_info(self):
        # Інкапсулює логіку отримання інформації про клієнта
    
    def get_transactions(self):
        # Інкапсулює логіку отримання транзакцій
```

**Переваги:**
- Ізоляція бізнес-логіки від HTTP-слою
- Легке тестування через мокування
- Повторне використання в різних контекстах

### 2. **Dependency Injection Pattern**
Автоматичне впровадження залежностей:

```python
def get_current_user(token: str = Depends(oauth2_scheme), 
                    db: Session = Depends(get_db)) -> User:
    # Функція-фабрика для створення користувача

@router.get("/profile")
def get_profile(current_user: User = Depends(get_current_user)):
    # current_user автоматично впроваджується
```

**Переваги:**
- Inversion of Control (IoC)
- Легке заміщення залежностей для тестування
- Зменшення зв'язності (loose coupling)

### 3. **Active Record Pattern (через SQLAlchemy ORM)**
Моделі інкапсулюють і дані, і поведінку:

```python
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    email = Column(String, unique=True)
    
    # Relation до транзакцій
    transactions = relationship("Transaction", back_populates="user")
```

### 4. **Strategy Pattern (в майбутніх розширеннях)**
Планується для різних стратегій категоризації:
- MCC-based categorization
- AI-based categorization  
- Manual categorization

---

## SOLID принципи в архітектурі

### **S** - Single Responsibility Principle
- `MonobankService` — тільки взаємодія з API Monobанку
- `CategorizationService` — тільки категоризація транзакцій
- `SecurityService` — тільки функції безпеки

### **O** - Open/Closed Principle  
- Можна додати нові сервіси без зміни існуючих
- CategorizationService приймає різні mapping словники через конструктор

### **L** - Liskov Substitution Principle
- Всі Pydantic схеми взаємозамінні в контексті BaseModel
- ORM моделі взаємозамінні в контексті SQLAlchemy Base

### **I** - Interface Segregation Principle
- Окремі Pydantic схеми для різних операцій (UserCreate ≠ UserResponse)
- Роутери розділені за доменами (auth ≠ transactions)

### **D** - Dependency Inversion Principle
- Роутери залежать від абстракцій (функції Depends), не від конкретних класів
- Сервіси отримують залежності через конструктор

---

## Безпека через ООП

### Інкапсуляція критичних даних:
```python
class User(Base):
    password_hash = Column(String)  # Не password!
    monobank_token_encrypted = Column(String)  # Не token!
    
    # Методи для безпечної роботи з паролями
    def verify_password(self, password: str) -> bool:
        return pwd_context.verify(password, self.password_hash)
```

### Абстракція складних операцій безпеки:
```python
class SecurityService:
    @staticmethod
    def create_access_token(data: dict):
        # Абстрагує деталі створення JWT
        
    @staticmethod  
    def get_password_hash(password: str):
        # Абстрагує деталі хешування
```

---

## Розширюваність архітектури

### Додавання нових банків:
```python
class PrivatBankService(BaseBankService):
    # Наслідування спільного інтерфейсу
    def get_transactions(self):
        # Специфічна реалізація для ПриватБанку
```

### Додавання нових AI агентів:
```python  
class BudgetAnalysisAgent(BaseAgent):
    def analyze(self, transactions: List[Transaction]):
        # Аналіз бюджету
        
class InvestmentAdviceAgent(BaseAgent):  
    def analyze(self, transactions: List[Transaction]):
        # Інвестиційні поради
```

---

## Висновок

Архітектура Nummus демонструє **глибоке застосування ООП принципів**:

1. **Модульність** через Service Layer та роутери
2. **Інкапсуляцію** в моделях та сервісах  
3. **Наслідування** в ORM та Pydantic схемах
4. **Поліморфізм** через уніфіковані інтерфейси
5. **Абстракцію** складних операцій у сервісах
6. **SOLID принципи** на всіх рівнях архітектури

Це забезпечує **легку підтримку**, **тестування** та **розширення** системи в майбутньому.