import unittest
import sqlite3
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import database


class TestPhase2(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.test_db = "test_woodworking.db"

    def setUp(self):
        if os.path.exists(self.test_db):
            os.remove(self.test_db)
        database.DB_NAME = self.test_db
        database.init_db()

    def tearDown(self):
        if os.path.exists(self.test_db):
            os.remove(self.test_db)

    def test_tc2_1_add_material(self):
        """TC-2.1: Додавання матеріалу"""
        mat_id = database.add_material("Дуб", "Дуб", "м³")
        self.assertIsNotNone(mat_id, "ID матеріалу не згенерувався")
        mats = database.get_materials()
        self.assertEqual(len(mats), 1)

    def test_tc2_3_delete_material_success(self):
        """TC-2.3: Видалення без надходжень"""
        mat_id = database.add_material("Сосна", "Сосна", "м³")
        database.delete_material(mat_id)
        self.assertEqual(len(database.get_materials()), 0, "Матеріал не було видалено")

    def test_tc2_4_delete_material_with_receipts(self):
        """TC-2.4: Видалення з надходженнями (заборона через FK)"""
        mat_id = database.add_material("Дуб", "Дуб", "м³")
        sup_id = database.add_supplier("ТОВ Ліс", "123", "Київ")
        database.add_receipt(mat_id, sup_id, 10.0, "2026-05-29", 100)

        with self.assertRaises(sqlite3.IntegrityError):
            database.delete_material(mat_id)

    def test_tc2_5_add_supplier(self):
        """TC-2.5: Додавання постачальника"""
        sup_id = database.add_supplier("ТОВ Ліс", "+380501234567", "Київ")
        self.assertIsNotNone(sup_id)
        self.assertEqual(len(database.get_suppliers()), 1)

    def test_tc2_6_add_receipt_and_inventory(self):
        """TC-2.6 та TC-2.8: Реєстрація надходження та перевірка залишків"""
        mat_id = database.add_material("Дуб", "Дуб", "м³")
        sup_id = database.add_supplier("ТОВ Ліс", "+38", "Київ")

        # Додаємо надходження 10.5 м³
        database.add_receipt(mat_id, sup_id, 10.5, "2026-05-29", 850.0)

        inventory = database.get_inventory()
        # inventory: (id, nazva, poroda, odynytsia, zalyshok)
        zalyshok = inventory[0][4]
        self.assertEqual(zalyshok, 10.5, "Залишок після надходження обчислено некоректно")

    def test_tc2_7_negative_quantity(self):
        """TC-2.7: Від'ємна кількість (валідація)"""
        mat_id = database.add_material("Дуб", "Дуб", "м³")
        sup_id = database.add_supplier("ТОВ Ліс", "+38", "Київ")

        with self.assertRaises(ValueError):
            database.add_receipt(mat_id, sup_id, -5.0, "2026-05-29", 850.0)


if __name__ == '__main__':
    unittest.main()