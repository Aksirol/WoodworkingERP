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

# --- DAO для модуля "Склад" (Фаза 2) ---

def get_materials():
    """Повертає список усіх матеріалів."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, nazva, poroda, odynytsia FROM MATERIAL ORDER BY nazva")
        return cursor.fetchall()

def add_material(nazva, poroda, odynytsia):
    """Додає новий матеріал."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO MATERIAL (nazva, poroda, odynytsia) VALUES (?, ?, ?)",
                       (nazva, poroda, odynytsia))
        conn.commit()
        return cursor.lastrowid

def delete_material(material_id):
    """Видаляє матеріал (успішно лише якщо немає пов'язаних надходжень/витрат)."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM MATERIAL WHERE id = ?", (material_id,))
        conn.commit()

def get_suppliers():
    """Повертає список усіх постачальників."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, nazva, kontakt, adresa FROM POSTACHALNYK ORDER BY nazva")
        return cursor.fetchall()

def add_supplier(nazva, kontakt, adresa):
    """Додає нового постачальника."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO POSTACHALNYK (nazva, kontakt, adresa) VALUES (?, ?, ?)",
                       (nazva, kontakt, adresa))
        conn.commit()
        return cursor.lastrowid

def add_receipt(material_id, postachalnyk_id, kilkist, data, tsina):
    """Реєструє надходження матеріалу."""
    if kilkist <= 0:
        raise ValueError("Кількість повинна бути більшою за нуль.")
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO NADHODZHENNYA (material_id, postachalnyk_id, kilkist, data, tsina_za_od) 
            VALUES (?, ?, ?, ?, ?)
        """, (material_id, postachalnyk_id, kilkist, data, tsina))
        conn.commit()

def get_inventory():
    """Обчислює залишки матеріалів (Надходження - Витрати)."""
    with get_connection() as conn:
        cursor = conn.cursor()
        query = """
            SELECT 
                m.id, 
                m.nazva, 
                m.poroda, 
                m.odynytsia,
                COALESCE(SUM(n.kilkist), 0) - COALESCE(
                    (SELECT SUM(v.kilkist) FROM VYTRATY v WHERE v.material_id = m.id), 0
                ) as zalyshok
            FROM MATERIAL m
            LEFT JOIN NADHODZHENNYA n ON m.id = n.material_id
            GROUP BY m.id
        """
        cursor.execute(query)
        return cursor.fetchall()

if __name__ == "__main__":
    # Для перевірки працездатності модуля окремо
    init_db()

