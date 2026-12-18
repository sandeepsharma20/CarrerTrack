from flask import Blueprint, render_template

ui_bp = Blueprint("ui", __name__, url_prefix="/ui")


@ui_bp.route("/")
def login_page():
    return render_template("login.html")


@ui_bp.route("/register")
def register_page():
    return render_template("register.html")


@ui_bp.route("/dashboard")
def dashboard_page():
    return render_template("dashboard.html")