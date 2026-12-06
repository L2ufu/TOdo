import tkinter as tk
from tkinter import ttk, messagebox

import logic
from storage import load_tasks

SORT_KEYS = {
    "Дата создания": "created_at",
    "Срок выполнения": "deadline",
    "Приоритет": "priority",
}


class App:
    def __init__(self, root):
        self.root = root
        self.root.title("To-Do список")
        self.root.geometry("900x500")

        self.tasks = load_tasks()

        self.create_widgets()
        self.refresh_table()

    def create_widgets(self):
        top = ttk.Frame(self.root)
        top.pack(fill="x", padx=10, pady=10)

        self.search_var = tk.StringVar()
        self.status_var = tk.StringVar(value="Все")
        self.priority_var = tk.StringVar(value="Все")
        self.sort_var = tk.StringVar(value="Дата создания")

        ttk.Label(top, text="Поиск:").pack(side="left")
        ttk.Entry(top, textvariable=self.search_var, width=20).pack(side="left", padx=5)

        ttk.Label(top, text="Статус:").pack(side="left")
        ttk.Combobox(top, textvariable=self.status_var,
                     values=["Все"] + logic.STATUSES,
                     state="readonly", width=14).pack(side="left", padx=5)

        ttk.Label(top, text="Приоритет:").pack(side="left")
        ttk.Combobox(top, textvariable=self.priority_var,
                     values=["Все"] + logic.PRIORITIES,
                     state="readonly", width=10).pack(side="left", padx=5)

        ttk.Label(top, text="Сортировка:").pack(side="left")
        ttk.Combobox(top, textvariable=self.sort_var,
                     values=list(SORT_KEYS),
                     state="readonly", width=16).pack(side="left", padx=5)

        for var in (self.search_var, self.status_var, self.priority_var, self.sort_var):
            var.trace_add("write", lambda *args: self.refresh_table())

        columns = ("title", "priority", "status", "deadline", "created_at")
        headings = ("Название", "Приоритет", "Статус", "Срок", "Создана")
        self.table = ttk.Treeview(self.root, columns=columns, show="headings")
        for col, text in zip(columns, headings):
            self.table.heading(col, text=text)
        self.table.pack(fill="both", expand=True, padx=10)

        bottom = ttk.Frame(self.root)
        bottom.pack(fill="x", padx=10, pady=10)
        ttk.Button(bottom, text="Добавить", command=self.add_task).pack(side="left", padx=5)
        ttk.Button(bottom, text="Изменить", command=self.edit_task).pack(side="left", padx=5)
        ttk.Button(bottom, text="Удалить", command=self.delete_task).pack(side="left", padx=5)

        self.new_status_var = tk.StringVar(value=logic.STATUSES[0])
        ttk.Label(bottom, text="Новый статус:").pack(side="left", padx=(30, 5))
        ttk.Combobox(bottom, textvariable=self.new_status_var,
                     values=logic.STATUSES,
                     state="readonly", width=14).pack(side="left", padx=5)
        ttk.Button(bottom, text="Применить", command=self.change_status).pack(side="left", padx=5)

    def refresh_table(self):
        for row in self.table.get_children():
            self.table.delete(row)

        tasks = logic.search_tasks(self.tasks, self.search_var.get())
        status = self.status_var.get()
        priority = self.priority_var.get()
        tasks = logic.filter_tasks(
            tasks,
            status=None if status == "Все" else status,
            priority=None if priority == "Все" else priority,
        )
        tasks = logic.sort_tasks(tasks, key=SORT_KEYS[self.sort_var.get()])

        for t in tasks:
            self.table.insert("", "end", iid=str(t["id"]),
                              values=(t["title"], t["priority"], t["status"],
                                      t["deadline"], t["created_at"]))

    def get_selected_id(self):
        selection = self.table.selection()
        if not selection:
            messagebox.showwarning("Внимание", "Сначала выберите задачу в таблице.")
            return None
        return int(selection[0])

    def delete_task(self):
        task_id = self.get_selected_id()
        if task_id is None:
            return
        if messagebox.askyesno("Подтверждение", "Удалить задачу?"):
            logic.delete_task(self.tasks, task_id)
            self.refresh_table()

    def add_task(self):
        self.open_form(None)

    def edit_task(self):
        task_id = self.get_selected_id()
        if task_id is None:
            return
        
        selected_task = None
        for task in self.tasks:
            if task["id"] == task_id:
                selected_task = task

        self.open_form(selected_task)

    def change_status(self):
        task_id = self.get_selected_id()
        if task_id is None:
            return

        new_status = self.new_status_var.get()
        logic.change_status(self.tasks, task_id, new_status)
        self.refresh_table()

    def open_form(self, task):
        window = tk.Toplevel(self.root)
        window.geometry("400x250")
        window.grab_set()

        if task is None:
            window.title("Новая задача")
        else:
            window.title("Редактирование задачи")

        title_var = tk.StringVar()
        description_var = tk.StringVar()
        deadline_var = tk.StringVar()
        priority_var = tk.StringVar(value="Средний")

        if task is not None:
            title_var.set(task["title"])
            description_var.set(task["description"])
            deadline_var.set(task["deadline"])
            priority_var.set(task["priority"])

        ttk.Label(window, text="Название:").grid(row=0, column=0, padx=10, pady=10, sticky="w")
        ttk.Entry(window, textvariable=title_var, width=30).grid(row=0, column=1)

        ttk.Label(window, text="Описание:").grid(row=1, column=0, padx=10, pady=10, sticky="w")
        ttk.Entry(window, textvariable=description_var, width=30).grid(row=1, column=1)

        ttk.Label(window, text="Срок (ГГГГ-ММ-ДД):").grid(row=2, column=0, padx=10, pady=10, sticky="w")
        ttk.Entry(window, textvariable=deadline_var, width=30).grid(row=2, column=1)

        ttk.Label(window, text="Приоритет:").grid(row=3, column=0, padx=10, pady=10, sticky="w")
        ttk.Combobox(window, textvariable=priority_var, values=logic.PRIORITIES,
                     state="readonly", width=27).grid(row=3, column=1)

        def save():
            title = title_var.get()
            description = description_var.get()
            deadline = deadline_var.get()
            priority = priority_var.get()

            try:
                if task is None:
                    logic.create_task(self.tasks, title, description, deadline, priority)
                else:
                    logic.edit_task(self.tasks, task["id"], title, description, deadline, priority)
            except ValueError as error:
                messagebox.showerror("Ошибка ввода", str(error), parent=window)
                return

            self.refresh_table()
            window.destroy()  

        ttk.Button(window, text="Сохранить", command=save).grid(row=4, column=1, pady=15, sticky="w")
        ttk.Button(window, text="Отмена", command=window.destroy).grid(row=4, column=1, pady=15, sticky="e")