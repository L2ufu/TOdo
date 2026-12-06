from datetime import datetime
from storage import save_tasks

STATUSES = ["Не выполнена", "В процессе", "Выполнена"]
PRIORITIES = ["Низкий", "Средний", "Высокий"]
PRIORITY_ORDER = {"Низкий": 1, "Средний": 2, "Высокий": 3}

def create_task(tasks, title, description, deadline, priority):
    if not tasks:
        new_id = 1
    else:
        new_id = max(t["id"] for t in tasks) + 1
    
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    new_task = {
        'id' : new_id,
        'title' : title,
        'description' : description,
        'created_at' : created_at,
        'deadline' : deadline,
        'priority' : priority,
        'status' : "Не выполнена"
    }
    tasks.append(new_task)
    save_tasks(tasks)
    return new_task

def delete_task(tasks, task_id):
    for task in tasks:
        if task["id"] == task_id:
            tasks.remove(task)
            save_tasks(tasks)
            return True
    return False

def edit_task(tasks, task_id, new_title, new_description, new_deadline, new_priority):
    for task in tasks:
        if task["id"] == task_id:
            task["title"] = new_title
            task["description"] = new_description
            task["deadline"] = new_deadline
            task["priority"] = new_priority
            save_tasks(tasks)
            return True
    return False

def search_tasks(tasks, query):
    query = query.strip().lower()
    return [t for t in tasks if query in t["title"].lower()]

def filter_tasks(tasks, status=None, priority=None):
    result = tasks
    if status:
        result = [t for t in result if t["status"] == status]
    if priority:
        result = [t for t in result if t["priority"] == priority]
    return result

def sort_tasks(tasks, key="created_at", reverse=False):
    if key == "priority":
        return sorted(tasks, key=lambda t: PRIORITY_ORDER[t["priority"]], reverse=reverse)
    return sorted(tasks, key=lambda t: t[key], reverse=reverse)

def change_status(tasks, task_id, new_status):
    for task in tasks:
        if task["id"] == task_id:
            task["status"] = new_status
            save_tasks(tasks)
            return True
    return False
