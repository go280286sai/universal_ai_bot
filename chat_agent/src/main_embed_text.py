from langchain_ollama.embeddings import OllamaEmbeddings
from langchain_chroma import Chroma


class OllamaEmbed:
    def __init__(self):
        self.embeddings = OllamaEmbeddings(
            model="nomic-embed-text:latest"
        )
        self.path = "src/files/chroma_langchain_db"
        self.path_data = "src/files/data.json"
        self.vector_store = Chroma(
            collection_name="data_collections",
            embedding_function=self.embeddings,
            persist_directory=self.path,
        )