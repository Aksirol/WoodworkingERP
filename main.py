import customtkinter as ctk
from database import init_db
from ui_materials import MaterialsFrame

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("green")


class MainWindow(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("ОМЗДП - Облік матеріалів і замовлень")
        self.geometry("1024x768")
        self.minsize(800, 600)

        # Бокова панель навігації
        self.sidebar = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar.pack(side="left", fill="y")

        self.logo_label = ctk.CTkLabel(self.sidebar, text="Меню", font=ctk.CTkFont(size=20, weight="bold"))
        self.logo_label.pack(padx=20, pady=(20, 30))

        self.btn_materials = ctk.CTkButton(self.sidebar, text="Склад сировини")
        self.btn_materials.pack(padx=20, pady=10, fill="x")

        self.btn_orders = ctk.CTkButton(self.sidebar, text="Замовлення (неактивно)", state="disabled")
        self.btn_orders.pack(padx=20, pady=10, fill="x")

        # Основна область для відображення модулів
        self.main_content = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.main_content.pack(side="right", fill="both", expand=True)

        # Ініціалізація та відображення модуля складу
        self.materials_module = MaterialsFrame(self.main_content)
        self.materials_module.pack(fill="both", expand=True)


if __name__ == "__main__":
    init_db()
    app = MainWindow()
    app.mainloop()