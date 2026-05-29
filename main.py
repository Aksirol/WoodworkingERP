import customtkinter as ctk
from database import init_db
from ui_materials import MaterialsFrame
from ui_orders import OrdersFrame
from ui_production import ProductionFrame
from ui_reports import ReportsFrame

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("green")


class MainWindow(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("ОМЗДП - Облік матеріалів і замовлень")
        self.geometry("1024x768")

        self.sidebar = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar.pack(side="left", fill="y")

        ctk.CTkLabel(self.sidebar, text="Меню", font=ctk.CTkFont(size=20, weight="bold")).pack(padx=20, pady=(20, 30))

        self.btn_materials = ctk.CTkButton(self.sidebar, text="Склад сировини", command=self.show_materials)
        self.btn_materials.pack(padx=20, pady=10, fill="x")

        self.btn_orders = ctk.CTkButton(self.sidebar, text="Замовлення", command=self.show_orders)
        self.btn_orders.pack(padx=20, pady=10, fill="x")

        self.btn_production = ctk.CTkButton(self.sidebar, text="Виробництво", command=self.show_production)
        self.btn_production.pack(padx=20, pady=10, fill="x")

        self.btn_reports = ctk.CTkButton(self.sidebar, text="Звіти", command=self.show_reports)
        self.btn_reports.pack(padx=20, pady=10, fill="x")

        self.main_content = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.main_content.pack(side="right", fill="both", expand=True)

        # Ініціалізуємо модулі
        self.materials_module = MaterialsFrame(self.main_content)
        self.orders_module = OrdersFrame(self.main_content)
        self.production_module = ProductionFrame(self.main_content)
        self.reports_module = ReportsFrame(self.main_content)

        # За замовчуванням показуємо склад
        self.show_materials()

    def hide_all(self):
        self.materials_module.pack_forget()
        self.orders_module.pack_forget()
        self.production_module.pack_forget()
        self.reports_module.pack_forget()

    def show_reports(self):
        self.hide_all()
        self.reports_module.pack(fill="both", expand=True)
        self.reports_module.refresh_all()

    def show_production(self):
        self.hide_all()
        self.production_module.pack(fill="both", expand=True)
        self.production_module.refresh_all()

    def show_materials(self):
        self.hide_all()
        self.materials_module.pack(fill="both", expand=True)

    def show_orders(self):
        self.hide_all()
        self.orders_module.pack(fill="both", expand=True)


if __name__ == "__main__":
    init_db()
    app = MainWindow()
    app.mainloop()