import pickle

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from src.main_embed_text import OllamaEmbed
from src.main_db import SQLiteDB

class SearchEmbedText(OllamaEmbed):
    def __init__(self):
        super().__init__()
    def create_search_model(self) -> bool:
        """Создание поисковой модели на основе данных из БД"""
        try:
            db = SQLiteDB()
            # Используем существующее подключение или создаем новое
            sentences_data = db.get_all_rows()

            if not sentences_data:
                print("❌ Нет данных для обучения модели")
                return False

            # Формирование текстов для векторизации
            sentences = []
            for el in sentences_data:
                parts = [
                    str(el.get('title', '')),
                    str(el.get('short_description', '')),
                    str(el.get('price', '')),
                    str(el.get('city', '')),
                    str(el.get('distance', '')),
                    str(el.get('gearbox', '')),
                    str(el.get('type_fuel', '')),
                    str(el.get('context', '')),
                    str(el.get('full_description', ''))
                ]
                combined = ' '.join(filter(None, parts))  # Убираем пустые строки
                sentences.append(combined)

            # Создание и сохранение модели
            vectorizer = TfidfVectorizer(encoding="utf-8", max_features=10000)
            data = vectorizer.fit_transform(sentences)

            with open("vectorizer.pkl", "wb") as f:
                pickle.dump((vectorizer, data, sentences), f)

            print(f"✅ Модель создана. Обработано {len(sentences)} записей.")
        except Exception as e:
            print(f"❌ Ошибка создания модели: {e}")
            return False
        finally:
            return True

    def search(self, query: str, k: int = 10) -> list:
        vectorizer, data, sentences = pickle.load(open("vectorizer.pkl", "rb"))
        query_vec = vectorizer.transform([query])
        scores = cosine_similarity(query_vec, data)[0]
        best_indices = np.argsort(scores)[-k:][::-1]
        results = []
        for idx in best_indices:
            if scores[idx] > 0:
                results.append(sentences[idx])
        return results


