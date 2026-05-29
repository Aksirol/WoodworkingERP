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

# --- DAO для модуля "Замовлення" (Фаза 3) ---

def get_clients():
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, nazva, kontakt, adresa FROM KLIENT ORDER BY nazva")
        return cursor.fetchall()

def add_client(nazva, kontakt, adresa):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO KLIENT (nazva, kontakt, adresa) VALUES (?, ?, ?)",
                       (nazva, kontakt, adresa))
        conn.commit()
        return cursor.lastrowid

def get_products():
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, nazva, typ, opys FROM VYRIB ORDER BY nazva")
        return cursor.fetchall()

def add_product(nazva, typ, opys):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO VYRIB (nazva, typ, opys) VALUES (?, ?, ?)",
                       (nazva, typ, opys))
        conn.commit()
        return cursor.lastrowid

def add_order(klient_id, data):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO ZAMOVLENNYA (klient_id, data, status) VALUES (?, ?, 'нове')",
                       (klient_id, data))
        conn.commit()
        return cursor.lastrowid

def get_orders():
    with get_connection() as conn:
        cursor = conn.cursor()
        query = """
            SELECT z.id, k.nazva, z.data, z.status 
            FROM ZAMOVLENNYA z
            JOIN KLIENT k ON z.klient_id = k.id
            ORDER BY z.id DESC
        """
        cursor.execute(query)
        return cursor.fetchall()

def get_order_items(zamovlennya_id):
    with get_connection() as conn:
        cursor = conn.cursor()
        query = """
            SELECT p.id, v.nazva, p.kilkist 
            FROM POZYTSIA p
            JOIN VYRIB v ON p.vyrib_id = v.id
            WHERE p.zamovlennya_id = ?
        """
        cursor.execute(query, (zamovlennya_id,))
        return cursor.fetchall()

def add_order_item(zamovlennya_id, vyrib_id, kilkist):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO POZYTSIA (zamovlennya_id, vyrib_id, kilkist) VALUES (?, ?, ?)",
                       (zamovlennya_id, vyrib_id, kilkist))
        conn.commit()

def update_order_status(order_id, new_status):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE ZAMOVLENNYA SET status = ? WHERE id = ?", (new_status, order_id))
        conn.commit()


# --- DAO для модуля "Виробництво" (Фаза 4) ---

def get_active_positions():
    """Повертає позиції із замовлень зі статусом 'у виробництві'."""
    with get_connection() as conn:
        cursor = conn.cursor()
        query = """
            SELECT p.id, z.id, v.nazva, p.kilkist, vr.id, vr.status
            FROM POZYTSIA p
            JOIN ZAMOVLENNYA z ON p.zamovlennya_id = z.id
            JOIN VYRIB v ON p.vyrib_id = v.id
            LEFT JOIN VYROBNYTSTVO vr ON p.id = vr.pozytsia_id
            WHERE z.status = 'у виробництві'
        """
        cursor.execute(query)
        return cursor.fetchall()


def start_production(pozytsia_id, data_pochatku):
    """Відкриває виробниче завдання (TC-4.1, TC-4.2)."""
    with get_connection() as conn:
        cursor = conn.cursor()
        # Перевірка на дублювання завдання
        cursor.execute("SELECT id FROM VYROBNYTSTVO WHERE pozytsia_id = ?", (pozytsia_id,))
        if cursor.fetchone():
            raise ValueError("Для цієї позиції вже є активне завдання")

        cursor.execute("INSERT INTO VYROBNYTSTVO (pozytsia_id, data_pochatku) VALUES (?, ?)",
                       (pozytsia_id, data_pochatku))
        conn.commit()


def add_expense(vyrobnytstvo_id, material_id, kilkist):
    """Списання матеріалу з перевіркою залишку (TC-4.3, TC-4.4)."""
    inventory = get_inventory()
    # Знаходимо поточний залишок потрібного матеріалу
    zalyshok = next((item[4] for item in inventory if item[0] == material_id), 0)

    if kilkist > zalyshok:
        raise ValueError("Недостатньо матеріалу на складі")

    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO VYTRATY (vyrobnytstvo_id, material_id, kilkist) VALUES (?, ?, ?)",
                       (vyrobnytstvo_id, material_id, kilkist))
        conn.commit()


def complete_production(vyrobnytstvo_id, data_kintsia):
    """Закриття завдання та автооновлення статусу замовлення (TC-4.5, TC-4.6)."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE VYROBNYTSTVO SET status='виконано', data_kintsia=? WHERE id=?",
                       (data_kintsia, vyrobnytstvo_id))

        # Отримуємо ID замовлення, до якого належить це завдання
        cursor.execute(
            "SELECT zamovlennya_id FROM POZYTSIA WHERE id = (SELECT pozytsia_id FROM VYROBNYTSTVO WHERE id=?)",
            (vyrobnytstvo_id,))
        order_row = cursor.fetchone()
        if not order_row: return
        order_id = order_row[0]

        # Перевіряємо, чи залишились невиконані позиції в цьому замовленні
        cursor.execute("""
            SELECT COUNT(*) FROM POZYTSIA p
            LEFT JOIN VYROBNYTSTVO vr ON p.id = vr.pozytsia_id
            WHERE p.zamovlennya_id = ? AND (vr.status IS NULL OR vr.status != 'виконано')
        """, (order_id,))

        # Якщо невиконаних позицій немає (0), закриваємо замовлення
        if cursor.fetchone()[0] == 0:
            cursor.execute("UPDATE ZAMOVLENNYA SET status='виконано' WHERE id=?", (order_id,))
        conn.commit()


def get_expenses(vyrobnytstvo_id):
    """Повертає витрати матеріалів за конкретним завданням (TC-4.7)."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT v.id, m.nazva, v.kilkist, m.odynytsia 
            FROM VYTRATY v
            JOIN MATERIAL m ON v.material_id = m.id
            WHERE v.vyrobnytstvo_id = ?
        """, (vyrobnytstvo_id,))
        return cursor.fetchall()


# --- DAO для модуля "Звіти" (Фаза 5) ---

def get_completed_orders_report(year_month=None):
    """
    Повертає перелік виконаних замовлень із деталізацією.
    year_month: рядок у форматі 'YYYY-MM' (наприклад, '2026-05') для фільтрації.
    """
    with get_connection() as conn:
        cursor = conn.cursor()
        query = """
            SELECT z.id, k.nazva, z.data, v.nazva, p.kilkist
            FROM ZAMOVLENNYA z
            JOIN KLIENT k ON z.klient_id = k.id
            JOIN POZYTSIA p ON z.id = p.zamovlennya_id
            JOIN VYRIB v ON p.vyrib_id = v.id
            WHERE z.status = 'виконано'
        """
        params = []
        if year_month:
            # Використовуємо LIKE для пошуку за роком і місяцем
            query += " AND z.data LIKE ?"
            params.append(f"{year_month}%")

        query += " ORDER BY z.data DESC"
        cursor.execute(query, params)
        return cursor.fetchall()

if __name__ == "__main__":
    # Для перевірки працездатності модуля окремо
    init_db()

