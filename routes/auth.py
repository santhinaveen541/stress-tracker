import re
import secrets
from functools import wraps

import mysql.connector
from flask import (Blueprint, render_template, request, redirect,
                   url_for, session, flash, abort)
from werkzeug.security import generate_password_hash, check_password_hash

from db import query_one, execute

auth_bp = Blueprint("auth", __name__)

USERNAME_RE = re.compile(r"^[A-Za-z0-9_]{3,30}$")
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def generate_csrf_token():
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(16)
    return session["csrf_token"]


@auth_bp.app_context_processor
def inject_csrf():
    return {"csrf_token": generate_csrf_token}


def check_csrf():
    sent = request.form.get("csrf_token", "")
    expected = session.get("csrf_token", "")
    if not expected or not secrets.compare_digest(sent.encode(), expected.encode()):
        abort(400)


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in first.", "error")
            return redirect(url_for("auth.login"))
        return view(*args, **kwargs)
    return wrapped


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        check_csrf()
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm", "")

        error = None
        if not USERNAME_RE.match(username):
            error = "Username: 3-30 letters, numbers or underscore."
        elif not EMAIL_RE.match(email) or len(email) > 100:
            error = "Enter a valid email address."
        elif len(password) < 8 or len(password) > 128:
            error = "Password must be 8 to 128 characters."
        elif password != confirm:
            error = "Passwords do not match."

        if error is None:
            try:
                execute(
                    "INSERT INTO users (username, email, password_hash) "
                    "VALUES (%s, %s, %s)",
                    (username, email, generate_password_hash(password)),
                )
            except mysql.connector.errors.IntegrityError:
                error = "Username or email already registered."
            else:
                flash("Account created. Please log in.", "success")
                return redirect(url_for("auth.login"))
        flash(error, "error")
    return render_template("register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        check_csrf()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = query_one(
            "SELECT id, username, password_hash FROM users WHERE email = %s",
            (email,),
        )
        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            return redirect(url_for("dashboard"))
        flash("Invalid email or password.", "error")
    return render_template("login.html")


@auth_bp.route("/logout", methods=["POST"])
def logout():
    check_csrf()
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("auth.login"))