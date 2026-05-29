import unittest
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import database


class TestPhase4(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.test_db = "test_woodworking.db"

    def setUp(self):
        if os.path.exists(self.test_db): os.remove(self.test_db)
        database.DB_NAME = self.test_db
        database.init_db()

    def _setup_mock_data(self):
        """Допоміжна функція: створює матеріал (10 м³), клієнта і замовлення у виробництві."""
        m_id = database.add_material("Дуб", "Дуб", "м³")
        s_id = database.add_supplier("Постачальник", "-", "-")
        database.add_receipt(m_id, s_id, 10.0, "2026-05-29", 100)

        c_id = database.add_client("Клієнт", "-", "-")
        o_id = database.add_order(c_id, "2026-05-29")
        p_id = database.add_product("Стілець", "-", "-")
        database.add_order_item(o_id, p_id, 2)
        database.update_order_status(o_id, "у виробництві")

        # Отримуємо ID позиції
        pos_id = database.get_active_positions()[0][0]
        return m_id, o_id, pos_id

    def test_tc4_1_and_4_2_task_creation(self):
        """TC-4.1, TC-4.2: Відкриття та дублювання завдання"""
        # ВИПРАВЛЕНО: додано підкреслення перед setup_mock_data
        _, _, pos_id = self._setup_mock_data()

        # Відкриття (TC-4.1)
        database.start_production(pos_id, "2026-05-29")
        active = database.get_active_positions()
        self.assertEqual(active[0][5], "у роботі")

        # Дублювання (TC-4.2) - має викликати помилку
        with self.assertRaises(ValueError):
            database.start_production(pos_id, "2026-05-29")

    def test_tc4_3_and_4_4_expenses(self):
        """TC-4.3, TC-4.4: Списання матеріалу"""
        # ВИПРАВЛЕНО: додано підкреслення
        m_id, _, pos_id = self._setup_mock_data()
        database.start_production(pos_id, "2026-05-29")
        task_id = database.get_active_positions()[0][4]

        # В межах залишку (TC-4.3, 3.5 м³)
        database.add_expense(task_id, m_id, 3.5)
        expenses = database.get_expenses(task_id)
        self.assertEqual(len(expenses), 1)

        # Поза залишком (TC-4.4, спроба списати ще 8 м³, коли залишилось 6.5)
        with self.assertRaises(ValueError):
            database.add_expense(task_id, m_id, 8.0)

    def test_tc4_5_and_4_6_complete_task(self):
        """TC-4.5, TC-4.6: Закриття завдання та автооновлення статусу замовлення"""
        # ВИПРАВЛЕНО: додано підкреслення
        _, o_id, pos_id = self._setup_mock_data()
        database.start_production(pos_id, "2026-05-29")
        task_id = database.get_active_positions()[0][4]

        database.complete_production(task_id, "2026-05-29")

        # Перевіряємо, чи оновилося замовлення
        orders = database.get_orders()
        status = next((o[3] for o in orders if o[0] == o_id), None)
        self.assertEqual(status, "виконано")


if __name__ == '__main__':
    unittest.main()