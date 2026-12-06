import json
import os

file_name = "task.json"

def load_tasks():
    if  not os.path.exists(file_name):
        return[]
    else:
        with open(file_name, "r", encoding = "utf-8") as file:
            return json.load(file)

def save_tasks(tasks):
    with open(file_name, "w", encoding="utf-8") as file:
        json.dump(tasks, file, ensure_ascii=False)