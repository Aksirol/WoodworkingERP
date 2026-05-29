import unittest
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import database


class TestPhase6E2E(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.test_db = "test_woodworking_e2e.db"

    def setUp(self):
        if os.path.exists(self.test_db): os.remove(self.test_db)
        database.DB_NAME = self.test_db
        database.init_db()

    def tearDown(self):
        if os.path.exists(self.test_db): os.remove(self.test_db)

    def test_tc6_1_and_6_7_full_lifecycle(self):
        """TC-6.1, TC-6.7: Повний цикл обліку (від закупівлі до звіту)"""
        # 1. Склад: Додаємо матеріал, постачальника та реєструємо надходження 20 м³
        m_id = database.add_material("Ясен", "Ясен", "м³")
        s_id = database.add_supplier("ТОВ ЛісПром", "+380671234567", "Львів")
        database.add_receipt(m_id, s_id, 20.0, "2026-05-29", 1500.0)

        # 2. Замовлення: Реєструємо клієнта, виріб та створюємо нове замовлення
        c_id = database.add_client("ФОП Ткач", "050...", "Київ")
        p_id = database.add_product("Стіл обідній", "Меблі", "Ясен, лак")
        o_id = database.add_order(c_id, "2026-05-29")
        database.add_order_item(o_id, p_id, 2)

        # Переводимо замовлення у виробництво
        database.update_order_status(o_id, "у виробництві")

        # 3. Виробництво: Відкриваємо завдання, списуємо матеріал та закриваємо
        pos_id = database.get_active_positions()[0][0]
        database.start_production(pos_id, "2026-05-29")

        task_id = database.get_active_positions()[0][4]
        # Списуємо 4.5 м³ на виробництво столів
        database.add_expense(task_id, m_id, 4.5)

        # Завершуємо завдання (це має автоматично закрити замовлення)
        database.complete_production(task_id, "2026-05-30")

        # 4. Звіти та перевірка фінального стану
        inv = database.get_inventory()
        self.assertEqual(inv[0][4], 15.5, "Залишок має бути 20 - 4.5 = 15.5")

        orders = database.get_orders()
        self.assertEqual(orders[0][3], "виконано", "Статус замовлення не змінився на 'виконано'")

        reports = database.get_completed_orders_report("2026-05")
        self.assertEqual(len(reports), 1, "Виконане замовлення не потрапило у звіт")

    def test_tc6_4_missing_db_recreation(self):
        """TC-6.4: Автоматичне відтворення БД у разі видалення файлу"""
        if os.path.exists(self.test_db):
            os.remove(self.test_db)

        database.init_db()
        self.assertTrue(os.path.exists(self.test_db), "Файл бази даних не був створений автоматично")


if __name__ == '__main__':
    unittest.main()