from langchain_core.messages import SystemMessage, HumanMessage
from langchain_core.tools import tool
from src.main_chat_ollama import MainChatOllama
from src.search_embed_text import SearchEmbedText
from langchain.agents import create_agent
from src.main_db import SQLiteDB
from ddgs import DDGS
import requests
from bs4 import BeautifulSoup

def get_html(url: str) -> str:
    response = requests.get(url, timeout=10)
    soup = BeautifulSoup(response.content, "html.parser")
    paragraphs = soup.find_all("p")
    return " ".join(p.get_text() for p in paragraphs)

@tool
def search_in_internet(query) -> list[str]:
    """
    Функция делает поиск запроса в интернет и возвращает текст,
    который нужен для ответа на запрос
    :param query:
    :return:
    """
    try:
        results = DDGS().text(query+"leng:uk", max_results=20)
        answer = []
        for result in results:
            print(result["href"])
            body = get_html(result["href"])
            if len(body)==0:
                continue
            answer.append(get_html(result["href"]))
        return answer
    except:
        return []

@tool
def get_data_from_database(query: str):
    """
        Выполнить SQL-запрос к таблице записей. Функция для запроса базы данных с целью получения информации для дальнейшего анализа
        название таблицы: records
        название колонок:
        title: название объявления <string>,
        year: год выпуска автомобиля <string>,
        url: адрес в интернете, где находится объявление <string>,
        short_description: короткое описание объявления <string>,
        price: цена машины в usd <number>,
        city: город в котором продается машина <string>,
        distance: Сколько тысяч километров проехала машина <string>,
        gearbox: тип коробки передач("Автомат", "Варіатор", "Гібридна", "Механічна", "Не вказано", "Редуктор", "Робот",
        "Роботизована", "Ручна / Механіка", "Типтронік")<string>,
        type_fuel: тип горючего ("Бензин", "Газ", "Газ/Бензин", "Гібрид", "Дизель") <string>,
        context: дополнительная информация к продажам("торг", "кредит", "обмен", "Був в ДТП", "Готовий до перевірок") <string>,
        full_description: Полное описание продаваемой машины <string>
        :param query:
        :return:
        """
    if not query.strip().upper().startswith("SELECT"):
        return "Error: Only SELECT queries are allowed"

    db = SQLiteDB()
    try:
        rows = db.get_query(query)
        db.close()
        if rows:
            return rows
        return "No data found"
    except Exception as e:
        db.close()
        return f"Database error: {str(e)}"

class QueryChatOllama(MainChatOllama, SearchEmbedText):
    def __init__(self):
        MainChatOllama.__init__(self)
        SearchEmbedText.__init__(self)

    def query(self, query: str) -> str:
        tools = [get_data_from_database, search_in_internet]

        prompt = SystemMessage(
            "Ты ассистент с доступом к базе данных и интернету. "
            "Если запрос касается объявлений о продаже машин (год, цена, город, пробег, коробка передач, топливо, описание), "
            "используй инструмент get_data_from_database. "
            "Если запрос касается общих фактов, характеристик, истории модели или новостей, "
            "используй инструмент search_in_internet. "
            "Запрос для search_in_internet должен быть на английском языке. "
            "Отвечай на русском языке."
        )

        agent = create_agent(self.chat, tools, system_prompt=prompt)
        result = agent.invoke({"messages": [HumanMessage(content=query)]})

        # Просто выводим все для отладки
        for i, msg in enumerate(result['messages']):
            print(f"\n--- Message {i} ---")
            print(f"Type: {msg.type if hasattr(msg, 'type') else 'unknown'}")
            print(f"Content: {msg.content}")
            if hasattr(msg, 'tool_calls') and msg.tool_calls:
                print(f"Tool calls: {msg.tool_calls}")
            if hasattr(msg, 'name'):
                print(f"Tool name: {msg.name}")

        for msg in reversed(result['messages']):
            if msg.content and not (hasattr(msg, 'tool_calls') and msg.tool_calls):
                return msg.content

        return "ok"
