from flask import Blueprint, render_template
from forms import UserForm

bp = Blueprint("auth", __name__)

@bp.route("/")
@bp.route("/login")
def login():
    form = UserForm()
    return render_template("Login.html", form=form)