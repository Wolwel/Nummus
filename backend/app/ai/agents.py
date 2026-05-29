import os
from dotenv import load_dotenv

# Базові інструменти LangChain
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage

from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.tools import tool
from app.db.session import SessionLocal
from app.models.transaction import Transaction

# Наші нові імпорти з langchain-classic для орхестрації
from langchain_classic.agents import create_tool_calling_agent, AgentExecutor

# Наші імпорти для бази даних
from app.db.session import SessionLocal
from app.models.transaction import Transaction

load_dotenv()

# 1. Перетворюємо нашу функцію на інструмент LangChain за допомогою декоратора @tool
@tool
def get_db_transactions() -> str:
    """Отримує список останніх транзакцій користувача з бази даних для аналізу."""
    db = SessionLocal()
    try:
        # Поки що беремо 10 останніх для тестів
        transactions = db.query(Transaction).order_by(Transaction.id.desc()).limit(10).all()
        if not transactions:
            return "В базі даних поки немає транзакцій."
            
        result = "Останні транзакції:\n"
        for t in transactions:
            amount_uah = t.amount / 100 if abs(t.amount) > 1000 else t.amount
            result += f"- Дата: {t.date}, Опис: {t.description}, Сума: {amount_uah} грн (MCC: {t.mcc})\n"
        return result
    except Exception as e:
        return f"Помилка доступу до бази: {e}"
    finally:
        db.close()


class AnalyzerAgent:
    """
    Аналітик: шукає патерни та аномалії у витратах.
    Реалізує принцип Single Responsibility - відповідає лише за сухий аналіз даних.
    """
    
    def __init__(self):
        # 2. Ініціалізуємо LLM від Google через LangChain
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            # Температура 0.2 робить його точним і логічним, а не креативним фантазером
            temperature=0.2, 
            api_key=os.getenv("GEMINI_API_KEY")
        )
        
        # 3. Список інструментів саме для цього агента
        self.tools = [get_db_transactions]
        
        # 4. Створюємо системний промпт (інструкцію)
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", """Ти — суворий фінансовий Аналітик (Analyzer Agent). 
            Твоя єдина задача — аналізувати надані транзакції. 
            Ти повинен:
            1. Підрахувати загальну суму.
            2. Згрупувати витрати.
            3. Знайти найменшу/найбільшу транзакцію (аномалію).
            Відповідай чітко, оперуй виключно цифрами. Не давай жодних порад!"""),
            ("human", "{input}"),
            # Місце для проміжних думок агента (scratchpad)
            ("placeholder", "{agent_scratchpad}"), 
        ])
        
        # 5. Збираємо агента та екзекутор (орхестратор)
        agent = create_tool_calling_agent(self.llm, self.tools, self.prompt)
        # verbose=True дозволить нам бачити в терміналі процес мислення агента!
        self.executor = AgentExecutor(agent=agent, tools=self.tools, verbose=True)

    def analyze(self, user_query: str) -> str:
        """Метод для запуску агента"""
        response = self.executor.invoke({"input": user_query})
        return response["output"]

class AdvisorAgent:
    """
    Фінансовий коуч: отримує сухий звіт від Аналітика і генерує емпатичні поради.
    Не має доступу до БД - використовує лише передані йому дані.
    """
    
    def __init__(self):
        # Температура вища (0.7), бо Коуч має бути емпатичним, людяним і креативним
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            temperature=0.7, 
            api_key=os.getenv("GEMINI_API_KEY")
        )
        
        # Промпт створено чітко за нашою специфікацією
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", """Ти — досвідчений фінансовий коуч з емпатією.
            Твоя задача: давати поради які:
            1. Базуються на наданих реальних даних
            2. Конкретні та виконувані
            3. Мотивують, а не лякають
            4. Пояснюють "чому", а не просто "що"
            
            Спілкуйся як дружній наставник, а не суворий бухгалтер."""),
            ("human", "Ось сухий звіт від нашого Аналітика щодо моїх витрат:\n{analyzer_report}\n\nБудь ласка, згенеруй 2-3 поради на основі цих даних.")
        ])
        
        # Збираємо простий ланцюжок через новий синтаксис LangChain (LCEL)
        # Оскільки інструменти не потрібні, AgentExecutor тут зайвий
        self.chain = self.prompt | self.llm

    def give_advice(self, analyzer_report: str) -> str:
        """Генерує поради на основі готового звіту"""
        # invoke приймає змінні, які ми вказали у промпті
        response = self.chain.invoke({"analyzer_report": analyzer_report})
        # Оскільки ми не використовуємо агента з інструментами, результат лежить у .content
        return response.content

class GoalTrackerAgent:
    """
    Мотиватор: відстежує прогрес фінансових цілей.
    Рахує математику (скільки треба відкладати) і перевіряє реалістичність плану.
    """
    
    def __init__(self):
        # Температура 0.4: нам потрібен баланс між точною математикою та мотивуючою емпатією
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            temperature=0.4, 
            api_key=os.getenv("GEMINI_API_KEY")
        )
        
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", """Ти — енергійний фінансовий Мотиватор (Goal Tracker Agent).
            Твоя задача:
            1. Вирахувати, скільки потрібно відкладати щомісяця для досягнення цілі.
            2. Оцінити, чи реалістичний цей план, порівнявши суму з доходом (відкладати понад 30% - важко, понад 50% - нереалістично).
            3. Використати звіт про витрати, щоб запропонувати конкретні категорії для економії.
            4. Писати підбадьорливо, мотивувати користувача та пояснювати розрахунки."""),
            ("human", """
            Мій дохід на місяць: {income} грн.
            Фінансова ціль: {goal_name}
            Потрібно зібрати: {target_amount} грн.
            Вже є: {current_amount} грн.
            Часу залишилось (місяців): {months_left}

            Ось звіт від Аналітика про мої поточні витрати:
            {analyzer_report}

            Розрахуй мій план, скажи чи він реалістичний, і порадь, де знайти ці гроші!
            """)
        ])
        
        # Знову використовуємо швидкий LCEL синтаксис (без AgentExecutor), 
        # бо агент працює з готовими змінними
        self.chain = self.prompt | self.llm

    def track_goal(self, income: float, goal_name: str, target_amount: float, current_amount: float, months_left: int, analyzer_report: str) -> str:
        """Аналізує ціль та генерує план дій"""
        response = self.chain.invoke({
            "income": income,
            "goal_name": goal_name,
            "target_amount": target_amount,
            "current_amount": current_amount,
            "months_left": months_left,
            "analyzer_report": analyzer_report
        })
        return response.content
@tool
def get_user_transactions(user_id: int) -> str:
    """Отримує останні банківські транзакції користувача з бази даних.
    Використовуй цей інструмент ЩОРАЗУ, коли користувач питає про свої витрати, бюджет або куди пішли гроші."""
    db = SessionLocal()
    try:
        # Витягуємо останні 10 транзакцій юзера
        transactions = db.query(Transaction).filter(Transaction.user_id == user_id).limit(10).all()
        
        if not transactions:
            return "У користувача поки немає транзакцій у базі."
        
        # Форматуємо результат для нейромережі
        result = "Ось останні транзакції користувача:\n"
        for t in transactions:
            result += f"- Дата: {t.date}, Опис: {t.description}, Сума: {t.amount} грн\n"
        return result
    except Exception as e:
        return f"Помилка доступу до бази: {e}"
    finally:
        db.close()

class ChatAgent:
    """Агент для розмовного чату з підтримкою інструментів (Function Calling)"""
    
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            google_api_key=os.getenv("GEMINI_API_KEY")
        )
        
        # Реєструємо наш інструмент
        self.tools = [get_user_transactions]
        
        # Створюємо промпт з місцем для історії та "думок" агента (scratchpad)
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", "Ти — досвідчений фінансовий коуч. Твоя задача — давати поради на основі реальних даних. "
                       "Якщо користувач питає про свої витрати — ОБОВ'ЯЗКОВО використай інструмент get_user_transactions."),
            MessagesPlaceholder(variable_name="history"),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ])
        
        # Збираємо агента з інструментами
        agent = create_tool_calling_agent(self.llm, self.tools, self.prompt)
        self.agent_executor = AgentExecutor(agent=agent, tools=self.tools, verbose=True)

    def chat(self, user_input: str, history: list, user_id: int) -> str:
        # Непомітно додаємо user_id до запиту, щоб агент знав, чиї дані шукати
        enhanced_input = f"{user_input} (Мій user_id: {user_id})"
        
        # Викликаємо AgentExecutor
        response = self.agent_executor.invoke({
            "input": enhanced_input,
            "history": history
        })
        
        return response["output"]
# ==========================================
# ПОВНЕ ТЕСТУВАННЯ МУЛЬТИАГЕНТНОЇ СИСТЕМИ
# ==========================================
if __name__ == "__main__":
    print("🕵️‍♂️ 1. Аналітик збирає сухі дані з БД...")
    analyzer = AnalyzerAgent()
    report = analyzer.analyze("Проаналізуй мої останні транзакції. Дай статистику.")
    print("\n📊 Звіт Аналітика:\n", report)
    print("\n" + "="*50 + "\n")
    
    print("🧙‍♂️ 2. Коуч готує загальні фінансові поради...")
    advisor = AdvisorAgent()
    advice = advisor.give_advice(report)
    print("\n💡 Поради Коуча:\n", advice)
    print("\n" + "="*50 + "\n")
    
    print("🎯 3. Мотиватор розраховує план для цілі...")
    tracker = GoalTrackerAgent()
    # Симулюємо дані користувача з нашої специфікації
    goal_plan = tracker.track_goal(
        income=25000, 
        goal_name="Новий ноутбук", 
        target_amount=50000, 
        current_amount=12000, 
        months_left=6, 
        analyzer_report=report
    )
    print("\n🚀 План від Мотиватора:\n", goal_plan)