import sqlite3
from datetime import date, datetime
from sqlite3 import Row
from typing import Union
from werkzeug.security import check_password_hash, generate_password_hash
from database import get_connection

RowList = Union[list[Row], str]

def _execute_write(query: str, params: tuple = ()) -> None:
    with get_connection() as connection:
        cursor = connection.cursor()
        cursor.execute(query, params)
        connection.commit()

def _fetch_all(query: str, params: tuple = ()) -> list[Row]:
    with get_connection() as connection:
        cursor = connection.cursor()
        cursor.execute(query, params)
        return cursor.fetchall()

def _fetch_one(query: str, params: tuple = ()) -> Row | None:
    with get_connection() as connection:
        cursor = connection.cursor()
        cursor.execute(query, params)
        return cursor.fetchone()

def create_user(username: str, password: str, confirm_password: str) -> str:
    try:
        username = username.strip()
        if len(username) < 3:
            return "Error: Username must have at least 3 characters."
        if len(password) < 6:
            return "Error: Password must have at least 6 characters."
        if password != confirm_password:
            return "Error: Passwords do not match."
        password_hash = generate_password_hash(password)
        _execute_write(
            """INSERT INTO users (username, password_hash, created_at) VALUES (?, ?, ?)""",
            (username, password_hash, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        )
        return "Account created successfully."
    except sqlite3.IntegrityError:
        return "Error: This username already exists."
    except sqlite3.Error as error:
        return f"SQLite error: {error}"

def authenticate_user(username: str, password: str) -> Row | None:
    user = _fetch_one("SELECT * FROM users WHERE username = ?", (username.strip(),))
    if user is None:
        return None
    if not check_password_hash(user["password_hash"], password):
        return None
    return user

def get_user_by_id(user_id: int) -> Row | None:
    return _fetch_one("SELECT * FROM users WHERE id = ?", (user_id,))

def add_task(user_id: int, title: str, description: str | None, status: str, priority: str, deadline: str | None) -> str:
    try:
        title = title.strip()
        description = description.strip() if description else None
        deadline = deadline or None
        if len(title) < 2:
            return "Error: Task title must have at least 2 characters."
        if status not in ("Pending", "In Progress", "Done"):
            return "Error: Invalid task status."
        if priority not in ("Low", "Medium", "High"):
            return "Error: Invalid priority."
        _execute_write(
            """
            INSERT INTO tasks (user_id, title, description, status, priority, deadline, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (user_id, title, description, status, priority, deadline, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        )
        return "Task added successfully."
    except sqlite3.Error as error:
        return f"SQLite error: {error}"

def update_task(task_id: int, user_id: int, title: str, description: str | None, status: str, priority: str, deadline: str | None) -> str:
    try:
        task = get_task_by_id(task_id, user_id)
        if task is None:
            return "Error: Task not found."
        title = title.strip()
        description = description.strip() if description else None
        deadline = deadline or None
        if len(title) < 2:
            return "Error: Task title must have at least 2 characters."
        _execute_write(
            """
            UPDATE tasks
            SET title = ?, description = ?, status = ?, priority = ?, deadline = ?, updated_at = ?
            WHERE id = ? AND user_id = ?
            """,
            (title, description, status, priority, deadline, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), task_id, user_id)
        )
        return "Task updated successfully."
    except sqlite3.Error as error:
        return f"SQLite error: {error}"

def delete_task(task_id: int, user_id: int) -> str:
    try:
        task = get_task_by_id(task_id, user_id)
        if task is None:
            return "Error: Task not found."
        _execute_write("DELETE FROM tasks WHERE id = ? AND user_id = ?", (task_id, user_id))
        return "Task deleted successfully."
    except sqlite3.Error as error:
        return f"SQLite error: {error}"

def get_task_by_id(task_id: int, user_id: int) -> Row | None:
    return _fetch_one("SELECT * FROM tasks WHERE id = ? AND user_id = ?", (task_id, user_id))

def get_user_tasks(user_id: int, status: str | None = None, priority: str | None = None, search_text: str | None = None) -> RowList:
    try:
        query = "SELECT * FROM tasks WHERE user_id = ?"
        params: list[object] = [user_id]
        if status:
            query += " AND status = ?"
            params.append(status)
        if priority:
            query += " AND priority = ?"
            params.append(priority)
        if search_text:
            query += " AND (title LIKE ? OR description LIKE ?)"
            params.append(f"%{search_text.strip()}%")
            params.append(f"%{search_text.strip()}%")
        query += """
            ORDER BY
                CASE priority WHEN 'High' THEN 1 WHEN 'Medium' THEN 2 WHEN 'Low' THEN 3 END,
                CASE status WHEN 'Pending' THEN 1 WHEN 'In Progress' THEN 2 WHEN 'Done' THEN 3 END,
                deadline IS NULL,
                deadline ASC,
                id DESC
        """
        return _fetch_all(query, tuple(params))
    except sqlite3.Error as error:
        return f"SQLite error: {error}"

def get_task_stats(user_id: int) -> dict[str, int]:
    tasks = _fetch_all("SELECT status, deadline FROM tasks WHERE user_id = ?", (user_id,))
    today = date.today().isoformat()
    total = len(tasks)
    completed = sum(1 for task in tasks if task["status"] == "Done")
    pending = sum(1 for task in tasks if task["status"] == "Pending")
    in_progress = sum(1 for task in tasks if task["status"] == "In Progress")
    overdue = sum(1 for task in tasks if task["deadline"] and task["deadline"] < today and task["status"] != "Done")
    return {"total": total, "completed": completed, "pending": pending, "in_progress": in_progress, "overdue": overdue}

def get_recent_tasks(user_id: int, limit: int = 5) -> RowList:
    try:
        return _fetch_all("SELECT * FROM tasks WHERE user_id = ? ORDER BY id DESC LIMIT ?", (user_id, limit))
    except sqlite3.Error as error:
        return f"SQLite error: {error}"
