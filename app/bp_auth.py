from flask import Blueprint, render_template, request, redirect, url_for, session
from forms import UserForm, RegisterForm
from werkzeug.security import generate_password_hash, check_password_hash
from sql import Database

bp = Blueprint("auth", __name__)

@bp.route("/", methods=["GET", "POST"])
@bp.route("/login", methods=["GET", "POST"])
def login():
    form = UserForm()
    if request.method == "POST":
        if form.login.data:
            name = form.username.data
            if (not isinstance(name, str)) or (name.strip()==""):
                return render_template("Login.html", form=form, message='Введите имя пользователя')
            name = name.strip()
            password = form.password.data
            if (not isinstance(password, str)) or (password.strip()==""):
                return render_template("Login.html", form=form, message='Введите пароль')
            with Database() as db:
                result = db.do_sql("SELECT id, password_hash FROM user WHERE username = (?)", (name, ), fetch=True)
            if result:
                id, password_hash = result[0][0], result[0][1]
                if check_password_hash(password_hash, password):
                    session.clear()
                    session["user_id"] = id
                    return redirect(url_for("tasks.tasks"))
                else:
                    return render_template("Login.html", form=form, message='Неверный пароль')
            else:
                return render_template("Login.html", form=form, message='Такого пользователя не существует')
        if form.register.data:
            return redirect(url_for("auth.register"))
    return render_template("Login.html", form=form)

@bp.route("/register", methods=["GET", "POST"])
def register():
    form = RegisterForm()
    if request.method == "POST":
        if form.register.data:
            name = form.username.data
            if (not isinstance(name, str)) or (name.strip()==""):
                return render_template("Register.html", form=form, message='Введите имя пользователя')
            name = name.strip()
            with Database() as db:
                if db.do_sql("SELECT username FROM user WHERE username = (?)", (name, ), fetch=True):
                    return render_template("Register.html", form=form, message='Пользователь с таким именем уже существует') 
            password = form.password.data
            if (not isinstance(password, str)) or (password.strip()==""):
                return render_template("Register.html", form=form, message='Введите пароль')
            submit_password = form.submit_password.data
            if (not isinstance(submit_password, str)) or (submit_password.strip()==""):
                return render_template("Register.html", form=form, message='Подтвердите пароль')
            if password!=submit_password:
                return render_template("Register.html", form=form, message='Пароли не совпадают')
            password_hash = generate_password_hash(password)
            with Database() as db:
                db.do_sql("INSERT INTO user (username, password_hash) VALUES (?, ?)", (name, password_hash))
                identificator = db.do_sql("SELECT id FROM user WHERE username = (?)", (name, ), fetch=True)[0][0]
                session.clear()
                session["user_id"] = identificator
            return redirect(url_for("tasks.tasks"))
        if form.login.data:
            return redirect(url_for("auth.login"))
    return render_template("Register.html", form=form)
