# TASK//FLOW

A personal task manager built with Flask.

## Features
- Create, view, edit, complete, undo and delete tasks
- Priority, optional description and due date
- All, Pending and Completed filters, with task counts
- CSRF protection, validation and a responsive layout

## Technology
Python, Flask, Flask-SQLAlchemy, SQLite, Flask-WTF, WTForms, Jinja2, Bootstrap 5 (from a CDN), custom CSS

## Folder structure
    task-flow/
    ├── main.py
    ├── requirements.txt
    ├── README.md
    ├── .gitignore
    ├── instance/.gitkeep
    ├── templates/   base, index, add_task, edit_task
    └── static/css/styles.css

## Installation and running
Needs Python 3.10 or newer. Run these inside the `task-flow` folder.

Windows (PowerShell):

    python -m venv .venv
    .venv\Scripts\python -m pip install -r requirements.txt
    .venv\Scripts\python main.py

macOS or Linux:

    python3 -m venv .venv
    .venv/bin/python -m pip install -r requirements.txt
    .venv/bin/python main.py

Open http://127.0.0.1:5000. The database `instance/tasks.db` is created on first run.

To keep a fixed secret key, set the `SECRET_KEY` environment variable.
The built-in server is for local use only.

## How CRUD works
| Operation | Route | Method |
|---|---|---|
| Create | `/add` | GET, POST |
| Read | `/` (`?status=pending` or `completed`) | GET |
| Update | `/edit/<id>` | GET, POST |
| Update status | `/complete/<id>` | POST |
| Delete | `/delete/<id>` | POST |
