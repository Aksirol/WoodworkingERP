import unittest
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import database


class TestPhase5(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.test_db = "test_woodworking.db"

    def setUp(self):
        if os.path.exists(self.test_db): os.remove(self.test_db)
        database.DB_NAME = self.test_db
        database.init_db()

    def test_tc5_1_and_5_5_inventory_correctness(self):
        """TC-5.1, TC-5.5: Коректність залишків (відповідність введеним даним)"""
        m_id = database.add_material("Сосна", "Сосна", "м³")
        s_id = database.add_supplier("Ліс", "-", "-")

        # 3 надходження: 5, 7, 3 м³
        database.add_receipt(m_id, s_id, 5.0, "2026-05-01", 100)
        database.add_receipt(m_id, s_id, 7.0, "2026-05-02", 100)
        database.add_receipt(m_id, s_id, 3.0, "2026-05-03", 100)

        # Створюємо фіктивне виробництво для списання
        c_id = database.add_client("К", "-", "-")
        o_id = database.add_order(c_id, "2026-05-10")
        p_id = database.add_product("В", "-", "-")
        database.add_order_item(o_id, p_id, 1)
        database.update_order_status(o_id, "у виробництві")
        pos_id = database.get_active_positions()[0][0]
        database.start_production(pos_id, "2026-05-10")
        task_id = database.get_active_positions()[0][4]

        # Витрати: 8 м³
        database.add_expense(task_id, m_id, 8.0)

        # Перевірка (15 - 8 = 7)
        inv = database.get_inventory()
        self.assertEqual(inv[0][4], 7.0)

    def test_tc5_2_zero_balance(self):
        """TC-5.2: Нульовий залишок у звіті"""
        m_id = database.add_material("Дуб", "Дуб", "м³")
        inv = database.get_inventory()
        # Матеріал має відображатися з залишком 0
        self.assertEqual(len(inv), 1)
        self.assertEqual(inv[0][4], 0.0)

    def test_tc5_3_date_filter(self):
        """TC-5.3: Фільтр за датою (виконані замовлення)"""
        c_id = database.add_client("Коваль", "-", "-")
        p_id = database.add_product("Стілець", "-", "-")  # Додаємо виріб для тесту

        # Квітневе замовлення
        o_apr = database.add_order(c_id, "2026-04-15")
        database.add_order_item(o_apr, p_id, 1)  # Прив'язуємо позицію до замовлення
        database.update_order_status(o_apr, "виконано")

        # Травневе замовлення
        o_may = database.add_order(c_id, "2026-05-20")
        database.add_order_item(o_may, p_id, 2)  # Прив'язуємо позицію до замовлення
        database.update_order_status(o_may, "виконано")

        # Фільтр "2026-04"
        orders_apr = database.get_completed_orders_report("2026-04")
        self.assertEqual(len(orders_apr), 1)
        self.assertTrue("2026-04" in orders_apr[0][2])

    def test_tc5_4_empty_report(self):
        """TC-5.4: Порожній звіт"""
        c_id = database.add_client("Коваль", "-", "-")
        p_id = database.add_product("Стілець", "-", "-")

        o_id = database.add_order(c_id, "2026-05-20")  # Замовлення "нове", не "виконано"
        database.add_order_item(o_id, p_id, 1)  # Прив'язуємо позицію

        orders = database.get_completed_orders_report()
        self.assertEqual(len(orders), 0)


if __name__ == '__main__':
    unittest.main()