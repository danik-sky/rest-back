from flask import Blueprint, render_template, url_for, redirect, request, session
from forms import TasksForm
from datetime import datetime
from sql import *

bp = Blueprint("tasks", __name__)

@bp.before_request
def check():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

@bp.route("/tasks", methods=["GET", "POST"])
def tasks():
    form = TasksForm()
    do_sql("CREATE TABLE IF NOT EXISTS tasks (user_id INTEGER, id INTEGER PRIMARY KEY, title TEXT NOT NULL, priority TEXT NOT NULL, deadline TEXT, is_done INTEGER DEFAULT 0, FOREIGN KEY (user_id) REFERENCES user (id))")
    message=""
    if request.method == "POST":
        if form.validate_on_submit() and form.submit_task.data:
            return redirect(url_for("tasks.create"), code=307)
        if form.quit.data:
            session.pop("user_id")
            return redirect(url_for("auth.login"))
        if form.date_sort.data:
            return redirect(url_for("tasks.sort_date"), code=307)
        elif form.priority_sort.data:
            return redirect(url_for("tasks.sort_priority"), code=307)
        for name in request.form:
            if "done" in name:
                id = int(name.split("_")[1])
                return redirect(url_for("tasks.task_is_done", id=id), code=307)
            elif "delete" in name:
                id = int(name.split("_")[1])
                return redirect(url_for("tasks.task_is_delete", id=id), code=307)
    user_id = session["user_id"]
    all_tasks = do_sql("SELECT * FROM tasks WHERE user_id = (?)", (user_id, ), fetch=True)
    return render_template("Tasks.html", form=form, message=message, tasks=all_tasks)

@bp.route("/create", methods=["POST"])
def create():
    form = TasksForm()
    name = form.task_name.data
    if (not isinstance(name, str)) or (name.strip()==""):
        message = 'Неккоректное имя пользователя'
        form.task_name.data = ""
        return render_template("Tasks.html", form=form, message=message)
    name = name.strip()
    priority = form.priority.data
    deadline = form.deadline.data
    form.task_name.data = ""
    user_id = session["user_id"]
    do_sql("INSERT INTO tasks (user_id, title, priority, deadline) VALUES (?, ?, ?, ?)", (user_id, name, priority, deadline))
    return redirect(url_for("tasks.tasks"))

@bp.route("/tasks/<int:id>/done", methods=["POST"])
def task_is_done(id):
    user_id = session["user_id"]
    do_sql("UPDATE tasks SET is_done = 1 WHERE id = (?) AND user_id = (?)", (id, user_id))
    return redirect(url_for("tasks.tasks"))

@bp.route("/tasks/<int:id>/delete", methods=["POST"])
def task_is_delete(id):
    user_id = session["user_id"]
    do_sql("DELETE FROM tasks WHERE id = (?) AND user_id = (?)", (id, user_id))
    return redirect(url_for("tasks.tasks"))

@bp.route("/tasks/sort/date", methods=["POST"])
def sort_date():
    do_sql("CREATE TABLE IF NOT EXISTS tasks_sorted (user_id INTEGER, id INTEGER PRIMARY KEY, title TEXT NOT NULL, priority TEXT NOT NULL, deadline TEXT, is_done INTEGER DEFAULT 0, FOREIGN KEY (user_id) REFERENCES user (id))")
    do_sql("INSERT INTO tasks_sorted (user_id, title, priority, deadline, is_done) SELECT user_id, title, priority, deadline, is_done FROM tasks ORDER BY deadline IS NULL, deadline ASC")
    do_sql("DROP TABLE tasks")
    do_sql("ALTER TABLE tasks_sorted RENAME TO tasks")
    return redirect(url_for("tasks.tasks"))

@bp.route("/tasks/sort/priority", methods=["POST"])
def sort_priority():
    do_sql("CREATE TABLE IF NOT EXISTS tasks_sorted (user_id INTEGER, id INTEGER PRIMARY KEY, title TEXT NOT NULL, priority TEXT NOT NULL, deadline TEXT, is_done INTEGER DEFAULT 0, FOREIGN KEY (user_id) REFERENCES user (id))")
    do_sql("INSERT INTO tasks_sorted (user_id, title, priority, deadline, is_done) SELECT user_id, title, priority, deadline, is_done FROM tasks ORDER BY CASE priority WHEN 'high' THEN 1 WHEN 'medium' THEN 2 ELSE 3 END ASC")
    do_sql("DROP TABLE tasks")
    do_sql("ALTER TABLE tasks_sorted RENAME TO tasks")
    return redirect(url_for("tasks.tasks"))