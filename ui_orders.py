import customtkinter as ctk
import database
from tkinter import messagebox
from datetime import date


class OrdersFrame(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master)

        self.tabview = ctk.CTkTabview(self)
        self.tabview.pack(fill="both", expand=True, padx=10, pady=10)

        self.tab_clients = self.tabview.add("Клієнти")
        self.tab_products = self.tabview.add("Вироби")
        self.tab_orders = self.tabview.add("Замовлення")

        self.setup_clients_tab()
        self.setup_products_tab()
        self.setup_orders_tab()

        self.tabview.configure(command=self.refresh_all)

    # --- Вкладка Клієнти ---
    def setup_clients_tab(self):
        form = ctk.CTkFrame(self.tab_clients)
        form.pack(fill="x", padx=10, pady=10)

        self.cl_name = ctk.CTkEntry(form, placeholder_text="Назва / ПІБ")
        self.cl_name.pack(side="left", padx=5, pady=5, expand=True, fill="x")
        self.cl_phone = ctk.CTkEntry(form, placeholder_text="Телефон")
        self.cl_phone.pack(side="left", padx=5, pady=5, expand=True, fill="x")

        ctk.CTkButton(form, text="Додати клієнта", command=self.add_client).pack(side="left", padx=5)

        self.cl_text = ctk.CTkTextbox(self.tab_clients, state="disabled")
        self.cl_text.pack(fill="both", expand=True, padx=10, pady=10)
        self.load_clients()

    def add_client(self):
        name = self.cl_name.get().strip()
        if not name:
            messagebox.showwarning("Помилка", "Назва обов'язкова!")
            return
        database.add_client(name, self.cl_phone.get().strip(), "")
        self.cl_name.delete(0, 'end')
        self.cl_phone.delete(0, 'end')
        self.refresh_all()

    def load_clients(self):
        self.cl_text.configure(state="normal")
        self.cl_text.delete("1.0", "end")
        for cl in database.get_clients():
            self.cl_text.insert("end", f"ID: {cl[0]} | {cl[1]} | {cl[2]}\n")
        self.cl_text.configure(state="disabled")

    # --- Вкладка Вироби ---
    def setup_products_tab(self):
        form = ctk.CTkFrame(self.tab_products)
        form.pack(fill="x", padx=10, pady=10)

        self.pr_name = ctk.CTkEntry(form, placeholder_text="Назва виробу (напр. Стілець)")
        self.pr_name.pack(side="left", padx=5, pady=5, expand=True, fill="x")

        ctk.CTkButton(form, text="Додати виріб", command=self.add_product).pack(side="left", padx=5)

        self.pr_text = ctk.CTkTextbox(self.tab_products, state="disabled")
        self.pr_text.pack(fill="both", expand=True, padx=10, pady=10)
        self.load_products()

    def add_product(self):
        name = self.pr_name.get().strip()
        if name:
            database.add_product(name, "Загальний", "")
            self.pr_name.delete(0, 'end')
            self.refresh_all()

    def load_products(self):
        self.pr_text.configure(state="normal")
        self.pr_text.delete("1.0", "end")
        for pr in database.get_products():
            self.pr_text.insert("end", f"ID: {pr[0]} | {pr[1]}\n")
        self.pr_text.configure(state="disabled")

    # --- Вкладка Замовлення ---
    def setup_orders_tab(self):
        top_frame = ctk.CTkFrame(self.tab_orders)
        top_frame.pack(fill="x", padx=10, pady=5)

        self.cb_clients = ctk.CTkOptionMenu(top_frame, values=["Немає клієнтів"])
        self.cb_clients.pack(side="left", padx=5)
        ctk.CTkButton(top_frame, text="Нове замовлення", command=self.create_order).pack(side="left", padx=5)

        # Управління статусом
        self.ord_id_entry = ctk.CTkEntry(top_frame, placeholder_text="ID Зам.", width=60)
        self.ord_id_entry.pack(side="left", padx=20)
        ctk.CTkButton(top_frame, text="У виробництво", fg_color="blue",
                      command=lambda: self.change_status('у виробництві')).pack(side="left", padx=5)
        ctk.CTkButton(top_frame, text="Скасувати", fg_color="red",
                      command=lambda: self.change_status('скасовано')).pack(side="left", padx=5)

        mid_frame = ctk.CTkFrame(self.tab_orders)
        mid_frame.pack(fill="x", padx=10, pady=5)

        self.cb_products = ctk.CTkOptionMenu(mid_frame, values=["Немає виробів"])
        self.cb_products.pack(side="left", padx=5)
        self.pos_qty = ctk.CTkEntry(mid_frame, placeholder_text="Кількість", width=80)
        self.pos_qty.pack(side="left", padx=5)
        ctk.CTkButton(mid_frame, text="Додати позицію до замовлення (ID введено вище)",
                      command=self.add_position).pack(side="left", padx=5)

        self.ord_text = ctk.CTkTextbox(self.tab_orders, state="disabled")
        self.ord_text.pack(fill="both", expand=True, padx=10, pady=5)
        self.load_orders()

    def create_order(self):
        cl_val = self.cb_clients.get()
        if cl_val.startswith("Немає"):
            return
        cl_id = int(cl_val.split(":")[0])
        ord_id = database.add_order(cl_id, date.today().isoformat())
        self.ord_id_entry.delete(0, 'end')
        self.ord_id_entry.insert(0, str(ord_id))
        self.refresh_all()

    def add_position(self):
        try:
            ord_id = int(self.ord_id_entry.get())
            pr_val = self.cb_products.get()
            pr_id = int(pr_val.split(":")[0])
            qty = int(self.pos_qty.get())
            if qty <= 0: raise ValueError
            database.add_order_item(ord_id, pr_id, qty)
            self.pos_qty.delete(0, 'end')
            self.refresh_all()
        except Exception:
            messagebox.showerror("Помилка", "Перевірте ID замовлення та кількість (має бути цілим числом > 0).")

    def change_status(self, new_status):
        try:
            ord_id = int(self.ord_id_entry.get())
            # TC-3.7: Заборона скасування виконаного/у виробництві (спрощена валідація)
            orders = database.get_orders()
            current_status = next((o[3] for o in orders if o[0] == ord_id), None)

            if new_status == 'скасовано' and current_status != 'нове':
                messagebox.showwarning("Заборона", "Скасувати можна лише 'нове' замовлення.")
                return

            # TC-3.4: Замовлення без позицій не можна передати у виробництво
            if new_status == 'у виробництві' and len(database.get_order_items(ord_id)) == 0:
                messagebox.showwarning("Помилка", "Додайте хоча б одну позицію")
                return

            database.update_order_status(ord_id, new_status)
            self.refresh_all()
        except ValueError:
            messagebox.showwarning("Помилка", "Введіть коректний ID замовлення.")

    def load_orders(self):
        self.ord_text.configure(state="normal")
        self.ord_text.delete("1.0", "end")
        for ord in database.get_orders():
            self.ord_text.insert("end",
                                 f"[{ord[3].upper()}] Замовлення #{ord[0]} | Клієнт: {ord[1]} | Дата: {ord[2]}\n")
            items = database.get_order_items(ord[0])
            for itm in items:
                self.ord_text.insert("end", f"   - {itm[1]} (x{itm[2]})\n")
            self.ord_text.insert("end", "-" * 40 + "\n")
        self.ord_text.configure(state="disabled")

    def refresh_all(self):
        self.load_clients()
        self.load_products()

        cls = [f"{c[0]}: {c[1]}" for c in database.get_clients()]
        if cls: self.cb_clients.configure(values=cls); self.cb_clients.set(cls[0])

        prs = [f"{p[0]}: {p[1]}" for p in database.get_products()]
        if prs: self.cb_products.configure(values=prs); self.cb_products.set(prs[0])

        self.load_orders()