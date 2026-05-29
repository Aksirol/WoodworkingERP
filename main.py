import customtkinter as ctk
from database import init_db

# Налаштування зовнішнього вигляду CustomTkinter
ctk.set_appearance_mode("System")  # "System", "Dark", "Light"
ctk.set_default_color_theme("green")  # Підійде для деревообробного підприємства


class MainWindow(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("ОМЗДП - Облік матеріалів і замовлень")
        self.geometry("1024x768")
        self.minsize(800, 600)

        # Тимчасовий напис для перевірки Фази 1
        self.label = ctk.CTkLabel(
            self,
            text="Головне вікно системи\nБаза даних успішно ініціалізована!",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        self.label.pack(expand=True)


if __name__ == "__main__":
    # 1. Ініціалізуємо БД перед запуском UI
    init_db()

    # 2. Запускаємо головне вікно
    app = MainWindow()
    app.mainloop()