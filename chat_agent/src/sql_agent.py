from langchain_classic.agents import AgentType
from langchain_community.agent_toolkits import create_sql_agent
from langchain_community.utilities import SQLDatabase
from langchain_ollama.llms import OllamaLLM
from langchain_community.agent_toolkits import SQLDatabaseToolkit

import warnings
warnings.filterwarnings("ignore")

# 1. Подключаемся к базе данных
db = SQLDatabase.from_uri("sqlite:///database.db")

# 2. Инициализируем языковую модель
llm = OllamaLLM(model="qcwind/qwen2.5-7B-instruct-Q4_K_M", temperature=0)

# 3. СОЗДАЕМ TOOLKIT (важно!)
toolkit = SQLDatabaseToolkit(db=db, llm=llm)

# 4. Упрощенный промпт для локальной модели
prefix = """
Ты SQL эксперт. У тебя есть доступ к базе данных.

Важно: Всегда сначала смотри структуру таблиц, потом пиши SQL запрос.
Отвечай только на русском языке.

План действий:
1. Посмотри какие таблицы есть: используй sql_db_list_tables
2. Посмотри структуру таблицы: используй sql_db_schema
3. Напиши SQL запрос: используй sql_db_query
4. Проанализируй результат и дай ответ
"""

# 5. Создаем агента с правильными параметрами
agent_executor = create_sql_agent(
    llm=llm,
    toolkit=toolkit,  # <-- передаем toolkit, а не db
    verbose=True,
    agent_type=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
    prefix=prefix,
    max_iterations=10,  # Ограничиваем итерации
    handle_parsing_errors=True  # Обрабатываем ошибки парсинга
)

# 6. Задаем вопрос
try:
    result = agent_executor.invoke({"input": "каких моделей в title больше всего продается, выведи 5 моделей по количеству, ответ на русском языке?"})
    print("\n" + "="*50)
    print("ОТВЕТ:")
    print(result["output"])
except Exception as e:
    print(f"Ошибка: {e}")