from langchain_ollama.chat_models import ChatOllama

class MainChatOllama:
    def __init__(self):
        self.chat = ChatOllama(
            model="llama3.1:8b",
            base_url="http://192.168.50.70:11434",  # Добавлен порт!
            temperature=0,
            num_predict=512,  # или max_tokens=512 в новых версиях
            top_k=40,  # Дополнительные параметры для стабильности
            top_p=0.9
        )
