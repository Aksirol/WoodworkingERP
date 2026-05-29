import unittest
import sqlite3
import os
import sys

# Додаємо кореневу папку до sys.path, щоб тести бачили наші основні модулі
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import database
from main import MainWindow


class TestPhase1(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Встановлюємо ім'я тестової бази даних, щоб не пошкодити основну
        cls.test_db = "test_woodworking.db"

    def setUp(self):
        # Перед кожним тестом видаляємо стару тестову БД і створюємо нову
        if os.path.exists(self.test_db):
            os.remove(self.test_db)

        database.DB_NAME = self.test_db
        database.init_db()

    def tearDown(self):
        # Після кожного тесту прибираємо за собою
        if os.path.exists(self.test_db):
            os.remove(self.test_db)

    def test_tc1_1_init_db(self):
        """TC-1.1: Перевірка створення файлу БД"""
        self.assertTrue(os.path.exists(self.test_db), "Файл бази даних не створено")

    def test_tc1_2_tables_created(self):
        """TC-1.2: Перевірка створення всіх таблиць"""
        expected_tables = {
            "POSTACHALNYK", "MATERIAL", "NADHODZHENNYA", "KLIENT",
            "ZAMOVLENNYA", "VYRIB", "POZYTSIA", "VYROBNYTSTVO", "VYTRATY"
        }
        with database.get_connection() as conn:
            cursor = conn.cursor()
            # Отримуємо список усіх користувацьких таблиць
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
            tables = {row[0] for row in cursor.fetchall()}

        self.assertEqual(tables, expected_tables, "Набір таблиць у БД не відповідає очікуваному")

    def test_tc1_3_foreign_keys(self):
        """TC-1.3: Перевірка цілісності зовнішніх ключів (Foreign Keys)"""
        with database.get_connection() as conn:
            cursor = conn.cursor()
            # Спроба додати замовлення для клієнта з неіснуючим ID (наприклад, 999)
            with self.assertRaises(sqlite3.IntegrityError):
                cursor.execute(
                    "INSERT INTO ZAMOVLENNYA (klient_id, data, status) VALUES (?, ?, ?)",
                    (999, '2026-05-29', 'нове')
                )

    def test_tc1_4_idempotency(self):
        """TC-1.4: Перевірка ідемпотентності init_db"""
        # Перший виклик init_db() вже відбувся у setUp(). Викликаємо вдруге.
        database.init_db()
        with database.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT count(*) FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
            count = cursor.fetchone()[0]

        self.assertEqual(count, 9, "Кількість таблиць змінилася після повторного виклику init_db (не ідемпотентно)")

    def test_tc1_5_main_window(self):
        """TC-1.5: Перевірка запуску головного вікна"""
        try:
            app = MainWindow()
            app.update()  # Примусово оновлюємо вікно для перевірки рендерингу інтерфейсу
            app.destroy()  # Одразу закриваємо, щоб тест не завис
        except Exception as e:
            self.fail(f"Ініціалізація головного вікна викликала помилку: {e}")


if __name__ == '__main__':
    unittest.main()