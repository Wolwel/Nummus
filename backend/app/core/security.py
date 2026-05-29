from passlib.context import CryptContext
from datetime import datetime, timedelta, timezone
from jose import jwt
from app.core.config import settings

"""
passlib і bcrypt - перетворення паролю на хеш
cryptography - шифрування токену монобанку (не хешування як паролі, а саме шифрування для безпеки)
python-jose - створення та верифікація JWT токенів для авторизації користувачів. Не потрібно буде вводити пароль кожен раз
"""

SECRET_KEY = "super-secret-key-for-diploma" 
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 # Токен буде жити 24 години


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_password_hash(password: str):
    """Шифрує пароль при реєстрації"""
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str):
    """Перевіряє, чи співпадає введений пароль з тим, що в базі"""
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(data: dict):
    """Генерує справжній JWT-пропуск для Swagger"""
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt