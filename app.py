import os
import sqlite3

from flask import Flask, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash

from database.db import (
    create_user,
    get_db,
    get_user_by_email,
    init_db,
    seed_db,
)

app = Flask(__name__)
# Fallback is for local development only; set SECRET_KEY in any real deployment.
app.secret_key = os.environ.get("SECRET_KEY", "dev-only-change-me")

with app.app_context():
    init_db()
    seed_db()


# ------------------------------------------------------------------ #
# Routes                                                              #
# ------------------------------------------------------------------ #

@app.route("/")
def landing():
    return render_template("landing.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if "user_id" in session:
        return redirect(url_for("profile"))

    if request.method == "GET":
        return render_template("register.html")

    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")

    def show_error(message):
        return render_template(
            "register.html", error=message, name=name, email=email
        ), 400

    if not name or not email or not password:
        return show_error("All fields are required.")

    local, _, domain = email.partition("@")
    if not local or "." not in domain or domain.startswith(".") or domain.endswith("."):
        return show_error("Please enter a valid email address.")

    if len(password) < 8:
        return show_error("Password must be at least 8 characters.")

    try:
        create_user(name, email, password)
    except sqlite3.IntegrityError:
        return show_error("An account with this email already exists.")

    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if "user_id" in session:
        return redirect(url_for("profile"))

    if request.method == "GET":
        return render_template("login.html")

    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")

    def show_error(message):
        return render_template(
            "login.html", error=message, email=email
        ), 401

    if not email or not password:
        return show_error("Email and password are required.")

    user = get_user_by_email(email)
    if user is None or not check_password_hash(user["password_hash"], password):
        return show_error("Invalid email or password.")

    session.clear()
    session["user_id"] = user["id"]
    session["name"] = user["name"]
    return redirect(url_for("profile"))


@app.route("/terms")
def terms():
    return render_template("terms.html")


@app.route("/privacy")
def privacy():
    return render_template("privacy.html")


# ------------------------------------------------------------------ #
# Placeholder routes — students will implement these                  #
# ------------------------------------------------------------------ #

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("landing"))


@app.route("/profile")
def profile():
    if session.get("user_id") is None:
        return redirect(url_for("login"))

    # Hardcoded sample data for the profile UI. Step 5 replaces these with DB queries.
    user = {
        "name": "Demo User",
        "email": "demo@spendly.com",
        "member_since": "1 January 2026",
        "initials": "DU",
    }

    stats = {
        "total_spent": 403.09,
        "transaction_count": 7,
        "top_category": "Transport",
    }

    transactions = [
        {"date": "22 Nov 2026", "description": "Weekly groceries", "category": "Food", "amount": 38.40},
        {"date": "18 Nov 2026", "description": "Monthly bus pass", "category": "Transport", "amount": 120.00},
        {"date": "14 Nov 2026", "description": "Winter jacket", "category": "Shopping", "amount": 64.20},
        {"date": "11 Nov 2026", "description": "Streaming subscription", "category": "Entertainment", "amount": 15.99},
        {"date": "08 Nov 2026", "description": "Pharmacy", "category": "Health", "amount": 30.00},
        {"date": "05 Nov 2026", "description": "Electricity bill", "category": "Bills", "amount": 89.00},
        {"date": "01 Nov 2026", "description": "Lunch with colleagues", "category": "Food", "amount": 45.50},
    ]

    categories = [
        {"name": "Transport", "total": 120.00, "percent": 30},
        {"name": "Bills", "total": 89.00, "percent": 22},
        {"name": "Food", "total": 83.90, "percent": 21},
        {"name": "Shopping", "total": 64.20, "percent": 16},
        {"name": "Health", "total": 30.00, "percent": 7},
        {"name": "Entertainment", "total": 15.99, "percent": 4},
    ]

    return render_template(
        "profile.html",
        user=user,
        stats=stats,
        transactions=transactions,
        categories=categories,
    )


@app.route("/expenses/add")
def add_expense():
    return "Add expense — coming in Step 7"


@app.route("/expenses/<int:id>/edit")
def edit_expense(id):
    return "Edit expense — coming in Step 8"


@app.route("/expenses/<int:id>/delete")
def delete_expense(id):
    return "Delete expense — coming in Step 9"


if __name__ == "__main__":
    app.run(debug=True, port=5001)
