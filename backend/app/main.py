from fastapi import FastAPI
from app.api.routers import auth, transactions, monobank, goals, chat


app = FastAPI(title="Nummus API")

# Реєструємо наші роутери ("каси")
app.include_router(auth.router, prefix="/api/auth", tags=["Auth"])
app.include_router(transactions.router, prefix="/api/transactions", tags=["Transactions"])
app.include_router(monobank.router, prefix="/api/monobank", tags=["Monobank"])
app.include_router(goals.router, prefix="/api/goals", tags=["Goals"])
app.include_router(chat.router, prefix="/api/chat", tags=["Chat"])