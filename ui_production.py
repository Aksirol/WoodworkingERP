import customtkinter as ctk
import database
from tkinter import messagebox
from datetime import date


class ProductionFrame(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master)

        # Розділення на ліву та праву панелі
        self.left_panel = ctk.CTkFrame(self)
        self.left_panel.pack(side="left", fill="both", expand=True, padx=10, pady=10)

        self.right_panel = ctk.CTkFrame(self)
        self.right_panel.pack(side="right", fill="both", expand=True, padx=10, pady=10)

        self.setup_left_panel()
        self.setup_right_panel()

    def setup_left_panel(self):
        ctk.CTkLabel(self.left_panel, text="Позиції у виробництві", font=ctk.CTkFont(weight="bold")).pack(pady=5)

        control_frame = ctk.CTkFrame(self.left_panel)
        control_frame.pack(fill="x", padx=5, pady=5)

        self.pos_id_entry = ctk.CTkEntry(control_frame, placeholder_text="ID Позиції", width=80)
        self.pos_id_entry.pack(side="left", padx=5)
        ctk.CTkButton(control_frame, text="Відкрити завдання", command=self.start_task).pack(side="left", padx=5)

        self.task_id_entry = ctk.CTkEntry(control_frame, placeholder_text="ID Завдання", width=80)
        self.task_id_entry.pack(side="left", padx=10)
        ctk.CTkButton(control_frame, text="Завершити", fg_color="#639922", command=self.complete_task).pack(side="left",
                                                                                                            padx=5)

        self.tasks_text = ctk.CTkTextbox(self.left_panel, state="disabled")
        self.tasks_text.pack(fill="both", expand=True, padx=5, pady=5)

        ctk.CTkButton(self.left_panel, text="Оновити список", command=self.load_tasks).pack(pady=5)

    def setup_right_panel(self):
        ctk.CTkLabel(self.right_panel, text="Списання матеріалів", font=ctk.CTkFont(weight="bold")).pack(pady=5)

        form = ctk.CTkFrame(self.right_panel)
        form.pack(fill="x", padx=5, pady=5)

        self.exp_task_entry = ctk.CTkEntry(form, placeholder_text="ID Завдання", width=90)
        self.exp_task_entry.pack(side="left", padx=5, pady=5)

        self.cb_materials = ctk.CTkOptionMenu(form, values=["Немає матеріалів"])
        self.cb_materials.pack(side="left", padx=5, pady=5, expand=True, fill="x")

        self.exp_qty_entry = ctk.CTkEntry(form, placeholder_text="Кількість", width=80)
        self.exp_qty_entry.pack(side="left", padx=5, pady=5)

        ctk.CTkButton(form, text="Списати", command=self.add_expense).pack(side="left", padx=5, pady=5)
        ctk.CTkButton(self.right_panel, text="Показати витрати за завданням (ID вище)",
                      command=self.load_expenses).pack(pady=5)

        self.exp_text = ctk.CTkTextbox(self.right_panel, state="disabled")
        self.exp_text.pack(fill="both", expand=True, padx=5, pady=5)

    def start_task(self):
        try:
            pos_id = int(self.pos_id_entry.get())
            database.start_production(pos_id, date.today().isoformat())
            self.pos_id_entry.delete(0, 'end')
            self.load_tasks()
        except ValueError as e:
            if "завдання" in str(e):
                messagebox.showerror("Помилка", str(e))
            else:
                messagebox.showerror("Помилка", "Введіть коректний ID позиції.")

    def complete_task(self):
        try:
            task_id = int(self.task_id_entry.get())
            database.complete_production(task_id, date.today().isoformat())
            self.task_id_entry.delete(0, 'end')
            self.load_tasks()
        except Exception as e:
            messagebox.showerror("Помилка", str(e))

    def add_expense(self):
        try:
            task_id = int(self.exp_task_entry.get())
            mat_val = self.cb_materials.get()
            if mat_val.startswith("Немає"): return

            mat_id = int(mat_val.split(":")[0])
            qty = float(self.exp_qty_entry.get().replace(',', '.'))

            database.add_expense(task_id, mat_id, qty)
            self.exp_qty_entry.delete(0, 'end')
            self.load_expenses()
            self.load_materials_combo()  # Оновлюємо залишки в меню
        except ValueError as e:
            messagebox.showerror("Помилка", str(e))

    def load_tasks(self):
        self.tasks_text.configure(state="normal")
        self.tasks_text.delete("1.0", "end")

        for pos in database.get_active_positions():
            status = pos[5] if pos[5] else "очікує"
            task_info = f"(Завдання ID: {pos[4]})" if pos[4] else ""
            self.tasks_text.insert("end", f"Позиція ID: {pos[0]} | Зам. #{pos[1]} | {pos[2]} (x{pos[3]})\n")
            self.tasks_text.insert("end", f"   Статус: {status} {task_info}\n")
            self.tasks_text.insert("end", "-" * 40 + "\n")

        self.tasks_text.configure(state="disabled")
        self.load_materials_combo()

    def load_materials_combo(self):
        # Показуємо в списку тільки ті матеріали, які є в наявності (> 0)
        mats = [f"{m[0]}: {m[1]} (Залишок: {m[4]:.2f} {m[3]})" for m in database.get_inventory() if m[4] > 0]
        if mats:
            self.cb_materials.configure(values=mats)
            self.cb_materials.set(mats[0])
        else:
            self.cb_materials.configure(values=["Немає матеріалів на складі"])

    def load_expenses(self):
        try:
            task_id = int(self.exp_task_entry.get())
            self.exp_text.configure(state="normal")
            self.exp_text.delete("1.0", "end")
            for exp in database.get_expenses(task_id):
                self.exp_text.insert("end", f"Витрата ID: {exp[0]} | {exp[1]} - {exp[2]} {exp[3]}\n")
            self.exp_text.configure(state="disabled")
        except ValueError:
            pass

    def refresh_all(self):
        self.load_tasks()