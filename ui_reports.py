import customtkinter as ctk
import database


class ReportsFrame(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master)

        self.tabview = ctk.CTkTabview(self)
        self.tabview.pack(fill="both", expand=True, padx=10, pady=10)

        self.tab_inv = self.tabview.add("Звіт залишків")
        self.tab_ord = self.tabview.add("Виконані замовлення")

        self.setup_inventory_tab()
        self.setup_orders_tab()

        self.tabview.configure(command=self.refresh_all)

    # --- Вкладка "Звіт залишків" ---
    def setup_inventory_tab(self):
        btn_frame = ctk.CTkFrame(self.tab_inv, fg_color="transparent")
        btn_frame.pack(fill="x", padx=10, pady=5)

        ctk.CTkButton(btn_frame, text="Оновити звіт", command=self.load_inventory_report).pack(side="left")

        self.inv_text = ctk.CTkTextbox(self.tab_inv, state="disabled", font=ctk.CTkFont(family="Consolas", size=14))
        self.inv_text.pack(fill="both", expand=True, padx=10, pady=5)
        self.load_inventory_report()

    def load_inventory_report(self):
        self.inv_text.configure(state="normal")
        self.inv_text.delete("1.0", "end")

        header = f"{'ID':<5} | {'Назва':<25} | {'Порода':<15} | {'Залишок':<10} | {'Од.':<5}\n"
        self.inv_text.insert("end", header + "-" * 70 + "\n")

        for item in database.get_inventory():
            # item: (id, nazva, poroda, odynytsia, zalyshok)
            line = f"{item[0]:<5} | {item[1]:<25} | {item[2]:<15} | {item[4]:<10.2f} | {item[3]:<5}\n"
            self.inv_text.insert("end", line)

        self.inv_text.configure(state="disabled")

    # --- Вкладка "Виконані замовлення" ---
    def setup_orders_tab(self):
        filter_frame = ctk.CTkFrame(self.tab_ord)
        filter_frame.pack(fill="x", padx=10, pady=5)

        ctk.CTkLabel(filter_frame, text="Фільтр (РРРР-ММ):").pack(side="left", padx=5)
        self.filter_entry = ctk.CTkEntry(filter_frame, placeholder_text="напр. 2026-05", width=120)
        self.filter_entry.pack(side="left", padx=5)

        ctk.CTkButton(filter_frame, text="Застосувати", command=self.load_orders_report).pack(side="left", padx=5)
        ctk.CTkButton(filter_frame, text="Показати всі", command=self.show_all_orders).pack(side="left", padx=5)

        self.ord_text = ctk.CTkTextbox(self.tab_ord, state="disabled", font=ctk.CTkFont(family="Consolas", size=14))
        self.ord_text.pack(fill="both", expand=True, padx=10, pady=5)
        self.load_orders_report()

    def show_all_orders(self):
        self.filter_entry.delete(0, 'end')
        self.load_orders_report()

    def load_orders_report(self):
        self.ord_text.configure(state="normal")
        self.ord_text.delete("1.0", "end")

        year_month = self.filter_entry.get().strip()
        orders = database.get_completed_orders_report(year_month if year_month else None)

        if not orders:
            self.ord_text.insert("end", "Виконаних замовлень не знайдено.\n")
        else:
            header = f"{'Зам.ID':<8} | {'Дата':<12} | {'Клієнт':<20} | {'Виріб':<20} | {'К-ть':<5}\n"
            self.ord_text.insert("end", header + "-" * 75 + "\n")
            for o in orders:
                # o: (id, клієнт, дата, виріб, кількість)
                line = f"#{o[0]:<7} | {o[2]:<12} | {o[1]:<20} | {o[3]:<20} | {o[4]:<5}\n"
                self.ord_text.insert("end", line)

        self.ord_text.configure(state="disabled")

    def refresh_all(self):
        self.load_inventory_report()
        self.load_orders_report()