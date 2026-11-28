from flask import Blueprint, render_template
from forms import UserForm, RegisterForm

bp = Blueprint("auth", __name__)

@bp.route("/")
@bp.route("/login")
def login():
    form = UserForm()
    return render_template("Login.html", form=form)

@bp.route("/register")
def register():
    form = RegisterForm()
    return render_template("Register.html", form=form)