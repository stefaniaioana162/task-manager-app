from flask import Flask, Response, flash, redirect, render_template, request, session, url_for
from config import DEBUG, SECRET_KEY
from database import create_tables
from logger_config import logger
from services import add_task, authenticate_user, create_user, delete_task, get_recent_tasks, get_task_by_id, get_task_stats, get_user_by_id, get_user_tasks, update_task

app: Flask = Flask(__name__)
app.secret_key = SECRET_KEY

def get_current_user():
    user_id = session.get("user_id")
    if not user_id:
        return None
    return get_user_by_id(user_id)

def login_required():
    return get_current_user()

def flash_service_message(message: str) -> None:
    category = "error" if message.startswith("Error") or message.startswith("SQLite") else "success"
    flash(message, category)

def safe_int(value: str | None) -> int | None:
    if value in (None, ""):
        return None
    try:
        return int(value)
    except ValueError:
        return None

@app.route("/register", methods=["GET", "POST"])
def register() -> str | Response:
    create_tables()
    if request.method == "POST":
        message = create_user(request.form.get("username", ""), request.form.get("password", ""), request.form.get("confirm_password", ""))
        flash_service_message(message)
        if not message.startswith("Error"):
            return redirect(url_for("login"))
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login() -> str | Response:
    create_tables()
    if request.method == "POST":
        user = authenticate_user(request.form.get("username", ""), request.form.get("password", ""))
        if user is None:
            flash("Invalid username or password.", "error")
            return redirect(url_for("login"))
        session.clear()
        session["user_id"] = user["id"]
        logger.info("User logged in.")
        return redirect(url_for("index"))
    return render_template("login.html")

@app.route("/logout")
def logout() -> Response:
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("login"))

@app.route("/")
def index() -> str | Response:
    create_tables()
    user = login_required()
    if user is None:
        return redirect(url_for("login"))
    status_filter = request.args.get("status", "")
    priority_filter = request.args.get("priority", "")
    search_text = request.args.get("search_text", "")
    tasks = get_user_tasks(user["id"], status_filter or None, priority_filter or None, search_text or None)
    return render_template("index.html", user=user, tasks=tasks, stats=get_task_stats(user["id"]), recent_tasks=get_recent_tasks(user["id"]), status_filter=status_filter, priority_filter=priority_filter, search_text=search_text)

@app.route("/add-task", methods=["POST"])
def add_task_route() -> Response:
    user = login_required()
    if user is None:
        return redirect(url_for("login"))
    message = add_task(user["id"], request.form.get("title", ""), request.form.get("description", ""), request.form.get("status", "Pending"), request.form.get("priority", "Medium"), request.form.get("deadline", ""))
    flash_service_message(message)
    logger.info("Add task form submitted.")
    return redirect(url_for("index"))

@app.route("/update-task", methods=["POST"])
def update_task_route() -> Response:
    user = login_required()
    if user is None:
        return redirect(url_for("login"))
    task_id = safe_int(request.form.get("task_id"))
    if task_id is None:
        flash("Please choose a valid task.", "error")
        return redirect(url_for("index"))
    message = update_task(task_id, user["id"], request.form.get("title", ""), request.form.get("description", ""), request.form.get("status", "Pending"), request.form.get("priority", "Medium"), request.form.get("deadline", ""))
    flash_service_message(message)
    logger.info("Update task form submitted.")
    return redirect(url_for("index"))

@app.route("/delete-task", methods=["POST"])
def delete_task_route() -> Response:
    user = login_required()
    if user is None:
        return redirect(url_for("login"))
    task_id = safe_int(request.form.get("task_id"))
    if task_id is None:
        flash("Please choose a valid task.", "error")
        return redirect(url_for("index"))
    message = delete_task(task_id, user["id"])
    flash_service_message(message)
    logger.info("Delete task form submitted.")
    return redirect(url_for("index"))

@app.route("/mark-done/<int:task_id>", methods=["POST"])
def mark_done_route(task_id: int) -> Response:
    user = login_required()
    if user is None:
        return redirect(url_for("login"))
    task = get_task_by_id(task_id, user["id"])
    if task is None:
        flash("Task not found.", "error")
        return redirect(url_for("index"))
    message = update_task(task_id, user["id"], task["title"], task["description"], "Done", task["priority"], task["deadline"])
    flash_service_message(message)
    return redirect(url_for("index"))

if __name__ == "__main__":
    create_tables()
    logger.info("Flask application started.")
    print("\nOpen the Task Manager here:")
    print("http://127.0.0.1:5000/")
    app.run(debug=DEBUG)
