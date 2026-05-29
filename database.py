import sqlite3
import os

DB_NAME = "woodworking.db"

def get_connection():
    """Створює та повертає з'єднання з базою даних із увімкненими зовнішніми ключами."""
    conn = sqlite3.connect(DB_NAME)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def init_db():
    """Ініціалізує базу даних, виконуючи скрипт schema.sql."""
    if not os.path.exists("schema.sql"):
        print("Помилка: Файл schema.sql не знайдено.")
        return

    with open("schema.sql", "r", encoding="utf-8") as f:
        schema_script = f.read()

    try:
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.executescript(schema_script)
            conn.commit()
        print("Базу даних успішно ініціалізовано.")
    except sqlite3.Error as e:
        print(f"Помилка при ініціалізації БД: {e}")

if __name__ == "__main__":
    # Для перевірки працездатності модуля окремо
    init_db()