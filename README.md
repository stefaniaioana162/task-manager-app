# Task Manager App

A Flask web application for managing personal tasks.

This project was built to practice Flask, SQLite, authentication, CRUD operations and a simple dashboard layout. The app helps users organize tasks by status, priority and deadline.

## Main Features

- User registration
- User login and logout
- Password hashing
- Add new tasks
- Edit tasks
- Delete tasks
- Mark tasks as completed
- Filter tasks by status or priority
- Add deadlines
- View dashboard statistics
- Store data in SQLite

## Technologies Used

- Python
- Flask
- SQLite
- HTML
- CSS
- Jinja templates
- Werkzeug password hashing
- Flask sessions

## Project Structure

```text
task_manager_app/
│
├── app.py
├── config.py
├── database.py
├── logger_config.py
├── services.py
├── README.md
├── requirements.txt
├── .gitignore
│
├── sql/
│   └── schema.sql
│
├── templates/
│   ├── index.html
│   ├── login.html
│   └── register.html
│
└── static/
    └── style.css
```

## How to Run the Project

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

Install the requirements:

```bash
pip install -r requirements.txt
```

Run the app:

```bash
python app.py
```

Open it in the browser:

```text
http://127.0.0.1:5000/
```

## What I Practiced

With this project, I practiced:

- Flask routing
- user authentication
- working with sessions
- password hashing
- SQLite database operations
- CRUD functionality
- filtering tasks
- dashboard statistics
- Jinja templates
- responsive CSS

## Possible Future Improvements

Some features I could add later:

- task categories
- reminders
- calendar view
- recurring tasks
- drag-and-drop task columns
- online deployment

## Author

Created as a Python and Flask portfolio project.
