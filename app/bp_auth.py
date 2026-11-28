from flask import Blueprint

bp = Blueprint("auth", __name__)

@bp.route("/")
@bp.route("/login")
def login():
    return "hi"