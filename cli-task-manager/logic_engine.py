"""Core CRUD operations for tasks."""

import uuid
from datetime_helper import now_utc, sort_by_due_date
from storage_manager import load_tasks, save_tasks

VALID_PRIORITIES = ("Low", "Medium", "High")
VALID_STATUSES = ("pending", "in_progress", "done")


def add_task(description: str, due_date: str = None,
             timezone: str = "UTC", priority: str = "Medium") -> dict:
    """Create and persist a new task. Returns the created task."""
    if priority not in VALID_PRIORITIES:
        raise ValueError(f"Priority must be one of {VALID_PRIORITIES}")

    task = {
        "id": str(uuid.uuid4()),
        "description": description,
        "created_at": now_utc(),
        "due_date": due_date,
        "timezone": timezone,
        "priority": priority,
        "status": "pending",
    }
    tasks = load_tasks()
    tasks.append(task)
    save_tasks(tasks)
    return task


def list_tasks(sort: bool = True, filter_status: str = None) -> list[dict]:
    """Return tasks, optionally filtered by status and sorted by due date."""
    tasks = load_tasks()
    if filter_status:
        tasks = [t for t in tasks if t.get("status") == filter_status]
    if sort:
        tasks = sort_by_due_date(tasks)
    return tasks


def update_task(task_id: str, **fields) -> dict:
    """Update fields on an existing task. Returns the updated task."""
    tasks = load_tasks()
    for task in tasks:
        if task["id"] == task_id:
            allowed = {"description", "due_date", "timezone", "priority", "status"}
            for key, value in fields.items():
                if key not in allowed:
                    raise ValueError(f"Cannot update field '{key}'")
                if key == "priority" and value not in VALID_PRIORITIES:
                    raise ValueError(f"Priority must be one of {VALID_PRIORITIES}")
                if key == "status" and value not in VALID_STATUSES:
                    raise ValueError(f"Status must be one of {VALID_STATUSES}")
                task[key] = value
            save_tasks(tasks)
            return task
    raise LookupError(f"No task found with id '{task_id}'")


def delete_task(task_id: str) -> dict:
    """Delete a task by ID. Returns the deleted task."""
    tasks = load_tasks()
    for i, task in enumerate(tasks):
        if task["id"] == task_id:
            removed = tasks.pop(i)
            save_tasks(tasks)
            return removed
    raise LookupError(f"No task found with id '{task_id}'")


def get_task(task_id: str) -> dict:
    """Fetch a single task by ID."""
    tasks = load_tasks()
    for task in tasks:
        if task["id"] == task_id:
            return task
    raise LookupError(f"No task found with id '{task_id}'")
