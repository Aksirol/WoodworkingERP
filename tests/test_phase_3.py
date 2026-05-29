import unittest
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import database


class TestPhase3(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.test_db = "test_woodworking.db"

    def setUp(self):
        if os.path.exists(self.test_db): os.remove(self.test_db)
        database.DB_NAME = self.test_db
        database.init_db()

    def tearDown(self):
        if os.path.exists(self.test_db): os.remove(self.test_db)

    def test_tc3_1_add_client(self):
        """TC-3.1: Реєстрація клієнта"""
        c_id = database.add_client("ФОП Коваль", "095", "Київ")
        self.assertEqual(len(database.get_clients()), 1)

    def test_tc3_2_new_order(self):
        """TC-3.2: Нове замовлення"""
        c_id = database.add_client("ФОП Коваль", "095", "Київ")
        o_id = database.add_order(c_id, "2026-05-29")
        orders = database.get_orders()
        self.assertEqual(orders[0][3], "нове")  # статус за замовчуванням

    def test_tc3_3_add_positions(self):
        """TC-3.3: Додавання позицій"""
        c_id = database.add_client("Клієнт", "", "")
        o_id = database.add_order(c_id, "2026-05-29")
        p_id = database.add_product("Стілець", "Меблі", "")

        database.add_order_item(o_id, p_id, 3)
        items = database.get_order_items(o_id)
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0][2], 3)  # Кількість

    def test_tc3_5_status_change(self):
        """TC-3.5: Зміна статусу нове→у виробництві"""
        c_id = database.add_client("Клієнт", "", "")
        o_id = database.add_order(c_id, "2026-05-29")

        database.update_order_status(o_id, "у виробництві")
        orders = database.get_orders()
        self.assertEqual(orders[0][3], "у виробництві")


if __name__ == '__main__':
    unittest.main()