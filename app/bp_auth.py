from flask import Blueprint, render_template, request, redirect, url_for
from forms import UserForm, RegisterForm
from sql import *

bp = Blueprint("auth", __name__)

@bp.route("/", methods=["GET", "POST"])
@bp.route("/login", methods=["GET", "POST"])
def login():
    form = UserForm()
    do_sql("CREATE TABLE IF NOT EXISTS user (id INTEGER PRIMARY KEY, username TEXT NOT NULL, password_hash TEXT NOT NULL)")
    if request.method == "POST":
        if form.login.data:
            name = form.username.data
            if (not isinstance(name, str)) or (name.strip()==""):
                return render_template("Login.html", form=form, message='Введите имя пользователя')
            name = name.strip()
            password = form.password.data
            if (not isinstance(password, str)) or (password.strip()==""):
                return render_template("Login.html", form=form, message='Введите пароль')
            password = password.strip()
    return render_template("Login.html", form=form)

@bp.route("/register", methods=["GET", "POST"])
def register():
    form = RegisterForm()
    return render_template("Register.html", form=form)
