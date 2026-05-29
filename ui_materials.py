import customtkinter as ctk
import database
from tkinter import messagebox
from datetime import date


class MaterialsFrame(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master)

        self.tabview = ctk.CTkTabview(self)
        self.tabview.pack(fill="both", expand=True, padx=10, pady=10)

        self.tab_materials = self.tabview.add("Матеріали")
        self.tab_suppliers = self.tabview.add("Постачальники")
        self.tab_receipts = self.tabview.add("Надходження")
        self.tab_inventory = self.tabview.add("Залишки")

        self.setup_materials_tab()
        self.setup_suppliers_tab()
        self.setup_receipts_tab()
        self.setup_inventory_tab()

        # Оновлюємо списки при перемиканні вкладок
        self.tabview.configure(command=self.refresh_all_data)

    # --- Вкладка "Матеріали" ---
    def setup_materials_tab(self):
        add_frame = ctk.CTkFrame(self.tab_materials)
        add_frame.pack(fill="x", padx=10, pady=10)

        self.mat_name_entry = ctk.CTkEntry(add_frame, placeholder_text="Назва")
        self.mat_name_entry.pack(side="left", padx=5, pady=5, expand=True, fill="x")
        self.mat_type_entry = ctk.CTkEntry(add_frame, placeholder_text="Порода")
        self.mat_type_entry.pack(side="left", padx=5, pady=5, expand=True, fill="x")
        self.mat_unit_entry = ctk.CTkEntry(add_frame, placeholder_text="Одиниця (м³)")
        self.mat_unit_entry.pack(side="left", padx=5, pady=5, expand=True, fill="x")

        ctk.CTkButton(add_frame, text="Додати", command=self.add_material).pack(side="left", padx=5, pady=5)

        self.materials_textbox = ctk.CTkTextbox(self.tab_materials, state="disabled")
        self.materials_textbox.pack(fill="both", expand=True, padx=10, pady=10)
        self.load_materials()

    def add_material(self):
        nazva = self.mat_name_entry.get().strip()
        poroda = self.mat_type_entry.get().strip()
        odynytsia = self.mat_unit_entry.get().strip()
        if not nazva or not odynytsia:
            messagebox.showwarning("Помилка", "Назва та одиниця обов'язкові!")
            return
        try:
            database.add_material(nazva, poroda, odynytsia)
            self.mat_name_entry.delete(0, 'end')
            self.mat_type_entry.delete(0, 'end')
            self.mat_unit_entry.delete(0, 'end')
            self.refresh_all_data()
        except Exception as e:
            messagebox.showerror("Помилка", str(e))

    def load_materials(self):
        self.materials_textbox.configure(state="normal")
        self.materials_textbox.delete("1.0", "end")
        for mat in database.get_materials():
            self.materials_textbox.insert("end", f"ID: {mat[0]} | Назва: {mat[1]} | Порода: {mat[2]} | Од: {mat[3]}\n")
        self.materials_textbox.configure(state="disabled")

    # --- Вкладка "Постачальники" ---
    def setup_suppliers_tab(self):
        add_frame = ctk.CTkFrame(self.tab_suppliers)
        add_frame.pack(fill="x", padx=10, pady=10)

        self.sup_name_entry = ctk.CTkEntry(add_frame, placeholder_text="Назва")
        self.sup_name_entry.pack(side="left", padx=5, pady=5, expand=True, fill="x")
        self.sup_contact_entry = ctk.CTkEntry(add_frame, placeholder_text="Контакт")
        self.sup_contact_entry.pack(side="left", padx=5, pady=5, expand=True, fill="x")
        self.sup_address_entry = ctk.CTkEntry(add_frame, placeholder_text="Адреса")
        self.sup_address_entry.pack(side="left", padx=5, pady=5, expand=True, fill="x")

        ctk.CTkButton(add_frame, text="Додати", command=self.add_supplier).pack(side="left", padx=5, pady=5)

        self.suppliers_textbox = ctk.CTkTextbox(self.tab_suppliers, state="disabled")
        self.suppliers_textbox.pack(fill="both", expand=True, padx=10, pady=10)
        self.load_suppliers()

    def add_supplier(self):
        nazva = self.sup_name_entry.get().strip()
        kontakt = self.sup_contact_entry.get().strip()
        adresa = self.sup_address_entry.get().strip()
        if not nazva:
            messagebox.showwarning("Помилка", "Назва обов'язкова!")
            return
        try:
            database.add_supplier(nazva, kontakt, adresa)
            self.sup_name_entry.delete(0, 'end')
            self.sup_contact_entry.delete(0, 'end')
            self.sup_address_entry.delete(0, 'end')
            self.refresh_all_data()
        except Exception as e:
            messagebox.showerror("Помилка", str(e))

    def load_suppliers(self):
        self.suppliers_textbox.configure(state="normal")
        self.suppliers_textbox.delete("1.0", "end")
        for sup in database.get_suppliers():
            self.suppliers_textbox.insert("end", f"ID: {sup[0]} | {sup[1]} | {sup[2]} | {sup[3]}\n")
        self.suppliers_textbox.configure(state="disabled")

    # --- Вкладка "Надходження" ---
    def setup_receipts_tab(self):
        form_frame = ctk.CTkFrame(self.tab_receipts)
        form_frame.pack(fill="x", padx=10, pady=10)

        self.rec_mat_cbox = ctk.CTkOptionMenu(form_frame, values=["Немає матеріалів"])
        self.rec_mat_cbox.pack(side="left", padx=5, pady=5, expand=True, fill="x")

        self.rec_sup_cbox = ctk.CTkOptionMenu(form_frame, values=["Немає постачальників"])
        self.rec_sup_cbox.pack(side="left", padx=5, pady=5, expand=True, fill="x")

        self.rec_qty_entry = ctk.CTkEntry(form_frame, placeholder_text="Кількість", width=80)
        self.rec_qty_entry.pack(side="left", padx=5, pady=5)

        self.rec_price_entry = ctk.CTkEntry(form_frame, placeholder_text="Ціна (₴)", width=80)
        self.rec_price_entry.pack(side="left", padx=5, pady=5)

        ctk.CTkButton(form_frame, text="Зареєструвати", command=self.add_receipt).pack(side="left", padx=5, pady=5)
        self.load_comboboxes()

    def add_receipt(self):
        mat_val = self.rec_mat_cbox.get()
        sup_val = self.rec_sup_cbox.get()

        if mat_val.startswith("Немає") or sup_val.startswith("Немає"):
            messagebox.showwarning("Помилка", "Додайте матеріали та постачальників!")
            return

        mat_id = int(mat_val.split(":")[0])
        sup_id = int(sup_val.split(":")[0])

        try:
            qty = float(self.rec_qty_entry.get().replace(',', '.'))
            price_str = self.rec_price_entry.get().replace(',', '.')
            price = float(price_str) if price_str else 0.0

            if qty <= 0:
                raise ValueError("Кількість має бути більше нуля")

            database.add_receipt(mat_id, sup_id, qty, date.today().isoformat(), price)
            self.rec_qty_entry.delete(0, 'end')
            self.rec_price_entry.delete(0, 'end')
            messagebox.showinfo("Успіх", "Надходження зареєстровано!")
            self.refresh_all_data()
        except ValueError as e:
            messagebox.showerror("Помилка", f"Некоректні числові дані:\n{e}")
        except Exception as e:
            messagebox.showerror("Помилка БД", str(e))

    def load_comboboxes(self):
        mats = [f"{m[0]}: {m[1]} ({m[3]})" for m in database.get_materials()]
        sups = [f"{s[0]}: {s[1]}" for s in database.get_suppliers()]

        if mats:
            self.rec_mat_cbox.configure(values=mats)
            self.rec_mat_cbox.set(mats[0])
        if sups:
            self.rec_sup_cbox.configure(values=sups)
            self.rec_sup_cbox.set(sups[0])

    # --- Вкладка "Залишки" ---
    def setup_inventory_tab(self):
        self.inventory_textbox = ctk.CTkTextbox(self.tab_inventory, state="disabled",
                                                font=ctk.CTkFont(family="Consolas", size=14))
        self.inventory_textbox.pack(fill="both", expand=True, padx=10, pady=10)
        self.load_inventory()

    def load_inventory(self):
        self.inventory_textbox.configure(state="normal")
        self.inventory_textbox.delete("1.0", "end")

        header = f"{'ID':<5} | {'Назва':<25} | {'Залишок':<10} | {'Од.':<6}\n"
        self.inventory_textbox.insert("end", header + "-" * 55 + "\n")

        for item in database.get_inventory():
            # item: id, nazva, poroda, odynytsia, zalyshok
            line = f"{item[0]:<5} | {item[1]:<25} | {item[4]:<10.2f} | {item[3]:<6}\n"
            self.inventory_textbox.insert("end", line)

        self.inventory_textbox.configure(state="disabled")

    def refresh_all_data(self):
        """Оновлює дані на всіх вкладках."""
        self.load_materials()
        self.load_suppliers()
        self.load_comboboxes()
        self.load_inventory()