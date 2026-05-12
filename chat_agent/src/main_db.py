from sqlite3 import OperationalError
import sqlite3
import time

class SQLiteDB:  # Переименовано
    def __init__(self, max_retries=3):
        self.max_retries = max_retries
        self.__conn = None
        self.__cur = None
        self.connect()

    def connect(self):
        for attempt in range(self.max_retries):
            try:
                self.__conn = sqlite3.connect(database="src/files/database.db")
                self.__conn.row_factory = sqlite3.Row  # Добавлено для удобного доступа по имени колонки
                self.__cur = self.__conn.cursor()
                return
            except OperationalError as e:
                if attempt < self.max_retries - 1:
                    time.sleep(2 ** attempt)
                else:
                    raise e

    def ensure_connection(self):
        try:
            if self.__conn:
                # Проверяем, не закрыто ли соединение
                self.__conn.cursor().execute("SELECT 1")
            else:
                self.connect()
        except:
            self.connect()

    def remove_table(self):
        self.ensure_connection()
        self.__cur.execute("DROP TABLE IF EXISTS records")
        self.__conn.commit()

    def create_table(self):
        self.ensure_connection()
        self.__cur.execute("""
            CREATE TABLE IF NOT EXISTS records
            (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT,
                year TEXT,
                url TEXT UNIQUE,
                short_description TEXT,
                price INTEGER,
                city TEXT,
                distance TEXT,
                gearbox TEXT,
                type_fuel TEXT,
                context TEXT,
                full_description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        self.__conn.commit()

    def add_row(self, item):
        self.ensure_connection()
        try:
            # SQLite использует ? вместо %s
            self.__cur.execute("""
                INSERT INTO records (title, year, url, short_description, price,
                                     city, distance, gearbox, type_fuel,
                                     context, full_description)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(url) DO UPDATE SET
                    title = excluded.title,
                    price = excluded.price,
                    short_description = excluded.short_description
            """, (
                item.get("title", ""),
                item.get("year", ""),
                item.get("url", ""),
                item.get("short_description", ""),
                item.get("price", 0),
                item.get("city", ""),
                item.get("distance", ""),
                item.get("gearbox", ""),
                item.get("type_fuel", ""),
                item.get("context", ""),
                item.get("full_description", "")
            ))
            self.__conn.commit()
        except Exception as e:
            self.__conn.rollback()
            print(f"❌ Ошибка добавления записи: {e}")
            raise

    def get_all_rows(self):
        self.ensure_connection()
        self.__cur.execute("SELECT * FROM records ORDER BY id")
        rows = self.__cur.fetchall()
        return [dict(row) for row in rows]  # SQLite.Row уже поддерживает dict

    def get_query(self, query: str):
        self.ensure_connection()
        self.__cur.execute(query)
        rows = self.__cur.fetchall()
        return [dict(row) for row in rows]

    def close(self):
        if self.__conn:
            self.__conn.close()