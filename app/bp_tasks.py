from flask import Blueprint, render_template, url_for, redirect, request, session
from forms import TasksForm
from datetime import datetime
from sql import Database

bp = Blueprint("tasks", __name__)

@bp.before_request
def check():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

@bp.route("/tasks", methods=["GET", "POST"])
def tasks():
    form = TasksForm()
    message = request.args.get("message", "")
    user_id = session["user_id"]
    with Database() as db:
        all_tasks = db.do_sql("SELECT * FROM tasks WHERE user_id = (?)", (user_id, ), fetch=True)
    if request.method == "POST":
        if form.validate_on_submit() and form.submit_task.data:
            return redirect(url_for("tasks.create"), code=307)
        if form.quit.data:
            session.clear()
            return redirect(url_for("auth.login"))
        if form.delete_user.data:
            with Database() as db:
                db.do_sql("DELETE FROM user WHERE id = (?)", (user_id, ))
                db.do_sql("DELETE FROM tasks WHERE user_id = (?)", (user_id, ))
            session.clear()
            return redirect(url_for("auth.login"))
        if form.date_sort.data:
            with Database() as db:
                all_tasks = db.do_sql("SELECT * FROM tasks WHERE user_id=(?) ORDER BY deadline IS NULL, deadline ASC", (user_id, ), fetch=True)
        elif form.priority_sort.data:
            with Database() as db:
                all_tasks = db.do_sql("SELECT * FROM tasks WHERE user_id=(?) ORDER BY CASE priority WHEN 'high' THEN 1 WHEN 'medium' THEN 2 ELSE 3 END ASC", (user_id, ), fetch=True)
        for name in request.form:
            if "done" in name:
                id = int(name.split("_")[1])
                return redirect(url_for("tasks.task_is_done", id=id), code=307)
            elif "delete" in name:
                id = int(name.split("_")[1])
                return redirect(url_for("tasks.task_is_delete", id=id), code=307)
    return render_template("Tasks.html", form=form, message=message, tasks=all_tasks)

@bp.route("/create", methods=["POST"])
def create():
    form = TasksForm()
    name = form.task_name.data
    if (not isinstance(name, str)) or (name.strip()==""):
        message = 'Неккоректное название задачи'
        form.task_name.data = ""
        return redirect(url_for("tasks.tasks", message=message))
    name = name.strip()
    priority = form.priority.data
    deadline = form.deadline.data
    form.task_name.data = ""
    user_id = session["user_id"]
    with Database() as db:
        db.do_sql("INSERT INTO tasks (user_id, title, priority, deadline) VALUES (?, ?, ?, ?)", (user_id, name, priority, deadline))
    return redirect(url_for("tasks.tasks"))

@bp.route("/tasks/<int:id>/done", methods=["POST"])
def task_is_done(id):
    user_id = session["user_id"]
    with Database() as db:
        db.do_sql("UPDATE tasks SET is_done = 1 WHERE id = (?) AND user_id = (?)", (id, user_id))
    return redirect(url_for("tasks.tasks"))

@bp.route("/tasks/<int:id>/delete", methods=["POST"])
def task_is_delete(id):
    user_id = session["user_id"]
    with Database() as db:
        db.do_sql("DELETE FROM tasks WHERE id = (?) AND user_id = (?)", (id, user_id))
    return redirect(url_for("tasks.tasks"))