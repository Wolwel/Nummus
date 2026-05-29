# Інструкція для створення діаграм проєкту Nummus

## Опис проєкту

**Nummus** - це система управління особистими фінансами (Personal Finance Management) на базі FastAPI + SQLAlchemy + PostgreSQL. Проєкт демонструє об'єктно-орієнтоване програмування через:
- Service Layer Pattern (MonobankService, CategorizationService)
- Dependency Injection через FastAPI Depends()
- ORM моделі (User, Transaction, Category)
- Pydantic валідацію даних

---

## ДІАГРАМА 1: Блок-схема алгоритму Request-Response Cycle

### Опис потоку:
Показує повний цикл обробки HTTP запиту від клієнта до відповіді сервера.

### Елементи блок-схеми (стандарт ISO 5807):

**Початок/Кінець (Овал):**
- "HTTP Request від клієнта"
- "HTTP Response 200 OK"
- "HTTP Response 401 Unauthorized"
- "HTTP Response 422 Validation Error"

**Процес (Прямокутник):**
1. "FastAPI Router отримує запит"
2. "Pydantic валідація вхідних даних"
3. "OAuth2PasswordBearer перехоплює токен"
4. "jwt.decode() розшифровує токен"
5. "get_current_user() запитує БД"
6. "MonobankService.get_transactions()"
7. "CategorizationService.get_category_by_mcc()"
8. "Збереження в БД через SQLAlchemy"
9. "Серіалізація відповіді через Pydantic"

**Рішення (Ромб):**
- "Потрібна автентифікація?" (Так/Ні)
- "Дані валідні?" (Так/Ні)
- "Токен присутній?" (Так/Ні)
- "Токен валідний?" (Так/Ні)
- "Користувач існує в БД?" (Так/Ні)

### Алгоритм потоку (покроково):

```
ПОЧАТОК (Овал)
↓
FastAPI Router отримує запит (Прямокутник)
↓
Pydantic валідація вхідних даних (Прямокутник)
↓
<Дані валідні?> (Ромб)
├─ НІ → HTTP 422 Validation Error (Овал-Кінець)
└─ ТАК → <Потрібна автентифікація?> (Ромб)
           ├─ НІ → Виконання бізнес-логіки (перейти до кроку 9)
           └─ ТАК → OAuth2PasswordBearer перехоплює токен (Прямокутник)
                    ↓
                    <Токен присутній?> (Ромб)
                    ├─ НІ → HTTP 401 Unauthorized (Овал-Кінець)
                    └─ ТАК → jwt.decode() розшифровує токен (Прямокутник)
                             ↓
                             <Токен валідний?> (Ромб)
                             ├─ НІ → HTTP 401 Unauthorized (Овал-Кінець)
                             └─ ТАК → get_current_user() запитує БД (Прямокутник)
                                      ↓
                                      <Користувач існує?> (Ромб)
                                      ├─ НІ → HTTP 401 Unauthorized (Овал-Кінець)
                                      └─ ТАК → Виконання бізнес-логіки:
                                               ↓
                                               MonobankService.get_transactions() (Прямокутник)
                                               ↓
                                               CategorizationService.get_category_by_mcc() (Прямокутник)
                                               ↓
                                               Збереження в БД через SQLAlchemy (Прямокутник)
                                               ↓
                                               Серіалізація відповіді через Pydantic (Прямокутник)
                                               ↓
                                               HTTP 200 OK + JSON Response (Овал-Кінець)
```

### Приклад конкретного ендпоїнту POST /api/monobank/sync:

```
ПОЧАТОК: POST /api/monobank/sync
↓
Router monobank.sync_transactions()
↓
Валідація: TokenRequest schema
↓
<Дані валідні?> → НІ → 422 Error
↓ ТАК
OAuth2 перевірка токена
↓
<Токен валідний?> → НІ → 401 Error
↓ ТАК
get_current_user() → User з БД
↓
<User має monobank_token?> → НІ → 400 Bad Request
↓ ТАК
MonobankService(token).get_transactions()
↓
Цикл по транзакціях:
  CategorizationService.get_category_by_mcc()
  Transaction.create()
  db.add()
↓
db.commit()
↓
200 OK: {"message": "Синхронізовано N транзакцій"}
КІНЕЦЬ
```

---

## ДІАГРАМА 2: Layered Architecture (Шарова архітектура)

### Опис:
Вертикальна структурна схема, що показує 5 шарів системи та їх взаємодію.

### Шари (зверху вниз):

**ШАР 1: PRESENTATION LAYER (API Layer)**
- Назва: "Presentation Layer (HTTP API)"
- Колір: Блакитний (#4A90E2)
- Компоненти:
  - auth.py (роутер автентифікації)
  - monobank.py (роутер Monobank API)
  - transactions.py (роутер транзакцій)
- Функція: "Приймає HTTP запити, повертає JSON відповіді"
- Технологія: FastAPI Router

**ШАР 2: VALIDATION LAYER**
- Назва: "Validation Layer (Data Transfer Objects)"
- Колір: Зелений (#50C878)
- Компоненти:
  - UserCreate (Pydantic schema)
  - Token (Pydantic schema)
  - TokenRequest (Pydantic schema)
- Функція: "Валідація типів даних, серіалізація/десеріалізація"
- Технологія: Pydantic BaseModel

**ШАР 3: BUSINESS LOGIC LAYER (Service Layer)**
- Назва: "Business Logic Layer (Services)"
- Колір: Помаранчевий (#FF8C42)
- Компоненти:
  - MonobankService (клас)
    - get_client_info()
    - get_transactions()
  - CategorizationService (клас)
    - get_category_by_mcc()
- Функція: "Бізнес-правила, інтеграції з зовнішніми API"
- Технологія: Python Classes (OOP)

**ШАР 4: DATA ACCESS LAYER (ORM Models)**
- Назва: "Data Access Layer (ORM)"
- Колір: Фіолетовий (#9B59B6)
- Компоненти:
  - User (SQLAlchemy Model)
  - Transaction (SQLAlchemy Model)
  - Category (SQLAlchemy Model)
- Функція: "Відображення таблиць БД на Python об'єкти"
- Технологія: SQLAlchemy ORM

**ШАР 5: PERSISTENCE LAYER (Database)**
- Назва: "Persistence Layer (Database)"
- Колір: Сірий (#34495E)
- Компоненти:
  - users (таблиця)
  - transactions (таблиця)
  - categories (таблиця)
- Функція: "Збереження даних, ACID транзакції"
- Технологія: PostgreSQL 15

### Стрілки між шарами (зверху вниз):

1. Presentation → Validation: "HTTP Request Body"
2. Validation → Presentation: "Validated Data / 422 Error"
3. Presentation → Business Logic: "Method Calls"
4. Business Logic → Data Access: "ORM Queries (db.query())"
5. Data Access → Persistence: "SQL Queries"
6. Persistence → Data Access: "Result Sets"

### Бічний модуль (паралельно всім шарам):

**CORE LAYER (поперечний модуль)**
- Колір: Жовтий (#F1C40F)
- Компоненти:
  - config.py (Settings клас)
  - security.py (JWT, bcrypt функції)
  - deps.py (get_db, get_current_user)
- Функція: "Спільна функціональність для всіх шарів"
- Зв'язок: Пунктирні стрілки до всіх шарів

---

## ДІАГРАМА 3: UML Class Diagram (Діаграма класів)

### Опис:
UML діаграма класів, що показує структуру ООП компонентів системи.

### ГРУПА 1: SERVICE CLASSES (Business Logic)

**Клас: MonobankService**
```
┌─────────────────────────────────────┐
│        MonobankService              │
├─────────────────────────────────────┤
│ - token: str                        │
│ - base_url: str                     │
├─────────────────────────────────────┤
│ + __init__(api_token: str)          │
│ + get_client_info(): dict           │
│ + get_transactions(account, days,   │
│   shift): list[dict]                │
└─────────────────────────────────────┘
```

**Клас: CategorizationService**
```
┌─────────────────────────────────────┐
│      CategorizationService          │
├─────────────────────────────────────┤
│ - mcc_mapping: dict[str, list[int]] │
├─────────────────────────────────────┤
│ + __init__(mapping?: dict)          │
│ + get_category_by_mcc(mcc: int):str │
└─────────────────────────────────────┘
```

### ГРУПА 2: ORM MODELS (Data Layer)

**Клас: User** (успадковує Base)
```
┌─────────────────────────────────────┐
│             User                    │
├─────────────────────────────────────┤
│ + id: int                           │
│ + email: str                        │
│ + password_hash: str                │
│ + monobank_token_encrypted: str     │
├─────────────────────────────────────┤
│ (методи успадковані від Base)       │
└─────────────────────────────────────┘
```

**Клас: Transaction** (успадковує Base)
```
┌─────────────────────────────────────┐
│          Transaction                │
├─────────────────────────────────────┤
│ + id: int                           │
│ + user_id: int                      │
│ + amount: float                     │
│ + description: str                  │
│ + mcc: int                          │
│ + date: datetime                    │
│ + category_id: int                  │
├─────────────────────────────────────┤
│ (методи успадковані від Base)       │
└─────────────────────────────────────┘
```

**Клас: Category** (успадковує Base)
```
┌─────────────────────────────────────┐
│           Category                  │
├─────────────────────────────────────┤
│ + id: int                           │
│ + name: str                         │
│ + mcc_codes: str                    │
├─────────────────────────────────────┤
│ (методи успадковані від Base)       │
└─────────────────────────────────────┘
```

**Клас: Base** (SQLAlchemy declarative_base)
```
┌─────────────────────────────────────┐
│        Base (Abstract)              │
├─────────────────────────────────────┤
│ __tablename__: str                  │
│ metadata: MetaData                  │
└─────────────────────────────────────┘
```

### ГРУПА 3: PYDANTIC SCHEMAS (Validation Layer)

**Клас: UserCreate** (успадковує BaseModel)
```
┌─────────────────────────────────────┐
│          UserCreate                 │
├─────────────────────────────────────┤
│ + email: EmailStr                   │
│ + password: str                     │
├─────────────────────────────────────┤
│ (методи від BaseModel:              │
│  model_validate, model_dump)        │
└─────────────────────────────────────┘
```

**Клас: Token** (успадковує BaseModel)
```
┌─────────────────────────────────────┐
│            Token                    │
├─────────────────────────────────────┤
│ + access_token: str                 │
│ + token_type: str                   │
└─────────────────────────────────────┘
```

**Клас: BaseModel** (Pydantic)
```
┌─────────────────────────────────────┐
│      BaseModel (Abstract)           │
├─────────────────────────────────────┤
│ + model_validate()                  │
│ + model_dump()                      │
│ + model_json_schema()               │
└─────────────────────────────────────┘
```

### ГРУПА 4: CORE CLASSES

**Клас: Settings** (успадковує BaseSettings)
```
┌─────────────────────────────────────┐
│          Settings                   │
├─────────────────────────────────────┤
│ + PROJECT_NAME: str                 │
│ + DATABASE_URL: str                 │
│ + SECRET_KEY: str                   │
├─────────────────────────────────────┤
│ (автоматичне завантаження з .env)   │
└─────────────────────────────────────┘
```

### ЗМІЯЗКИ МІЖ КЛАСАМИ (UML Relationships):

**1. Inheritance (Наслідування) - суцільна лінія з порожнім трикутником:**
- User ──▷ Base
- Transaction ──▷ Base
- Category ──▷ Base
- UserCreate ──▷ BaseModel
- Token ──▷ BaseModel
- Settings ──▷ BaseSettings

**2. Association (Асоціація) - суцільна лінія зі стрілкою:**
- User ──→ Transaction (1 to Many) - позначити "1" біля User, "*" біля Transaction
- Category ──→ Transaction (1 to Many) - позначити "1" біля Category, "*" біля Transaction

**3. Dependency (Залежність) - пунктирна лінія зі стрілкою:**
- MonobankService ⋯→ requests (зовнішня бібліотека)
- CategorizationService ⋯→ MCC_MAPPING (константа)

**4. Composition (Композиція) - суцільна лінія з закритим ромбом:**
- Router (auth.py) ◆──→ MonobankService (створює екземпляр)
- Router (monobank.py) ◆──→ CategorizationService (створює екземпляр)

### РОЗТАШУВАННЯ НА ДІАГРАМІ:

```
Верх:
┌─────────────┬─────────────┬─────────────┐
│   Settings  │             │             │
└─────────────┘             │             │
                            │             │
Середина-ліво:              │  Середина-право:
┌──────────────────┐        │  ┌─────────────────┐
│ MonobankService  │        │  │  UserCreate     │
└──────────────────┘        │  │  Token          │
┌──────────────────┐        │  └─────────────────┘
│ Categorization   │        │
│    Service       │        │
└──────────────────┘        │
                            │
Низ:                        │
┌─────┬────────────┬────────▼───┐
│User │Transaction │  Category  │
└─────┴────────────┴────────────┘
       ▲                   ▲
       └───────┬───────────┘
              Base
```

---

## ДОДАТКОВА ІНФОРМАЦІЯ ДЛЯ СТВОРЕННЯ ДІАГРАМ

### Стиль оформлення:
- **Шрифт**: Sans-serif (Arial, Helvetica)
- **Розмір тексту класів**: 12pt
- **Розмір тексту атрибутів**: 10pt
- **Товщина ліній**: 2px
- **Стиль блок-схеми**: ISO 5807 standard
- **Стиль UML**: UML 2.5 standard

### Кольорова схема:
- **API Layer**: #4A90E2 (блакитний)
- **Validation**: #50C878 (зелений)
- **Business Logic**: #FF8C42 (помаранчевий)
- **Data Layer**: #9B59B6 (фіолетовий)
- **Database**: #34495E (темно-сірий)
- **Core**: #F1C40F (жовтий)

### Розміри елементів:
- **Прямокутник процесу**: 180px × 60px
- **Ромб рішення**: 160px × 80px
- **Овал початок/кінець**: 140px × 50px
- **Клас UML**: 250px × автоматична висота
- **Відстань між блоками**: 50px

---

## КОНКРЕТНІ ПРИКЛАДИ КОДУ ДЛЯ КОНТЕКСТУ

### Приклад 1: Dependency Injection в роутері
```python
@router.post("/sync")
def sync_transactions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    mono_service = MonobankService(current_user.monobank_token_encrypted)
    cat_service = CategorizationService()
    # ... бізнес-логіка
```

### Приклад 2: Валідація через Pydantic
```python
class UserCreate(BaseModel):
    email: EmailStr  # Автоматична валідація email
    password: str

@router.post("/register")
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    # user_data вже провалідовано, інакше 422 Error
```

### Приклад 3: ORM зв'язки
```python
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    transactions = relationship("Transaction", back_populates="user")

class Transaction(Base):
    __tablename__ = "transactions"
    user_id = Column(Integer, ForeignKey("users.id"))
    user = relationship("User", back_populates="transactions")
```

---

## ІНСТРУКЦІЯ ДЛЯ AI ГЕНЕРАТОРА ДІАГРАМ

Створи 3 діаграми на основі інформації вище:

**Діаграма 1**: Блок-схема у стилі ISO 5807 з овалами (початок/кінець), прямокутниками (процеси), ромбами (рішення). Покажи повний потік від HTTP Request до Response з усіма перевірками та помилками.

**Діаграма 2**: Вертикальна layered architecture з 5 прямокутними шарами, стрілками між ними та описом технологій. Додай бічний модуль Core Layer з пунктирними зв'язками.

**Діаграма 3**: UML Class Diagram з прямокутними класами (3 секції: назва, атрибути, методи), стрілками наслідування (порожній трикутник), асоціації (суцільна лінія з кардинальністю 1:N), залежності (пунктир).

Використовуй вказану кольорову схему, розміри та стиль оформлення.