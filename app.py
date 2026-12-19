from flask import Flask, render_template, request, redirect, url_for, session, flash
from functools import wraps
from datetime import date
import database
import os

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-key")


# Login protection
def login_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return func(*args, **kwargs)
    return wrapper


# Home
@app.route("/")
def home():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


# Register
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")

        if not username or not email or not password:
            flash("Please fill all fields.")
        elif len(password) < 8:
            flash("Password must have at least 8 characters.")
        elif database.register_user(username, email, password):
            flash("Registration successful. Please login.")
            return redirect(url_for("login"))
        else:
            flash("Username or email already exists.")

    return render_template("register.html")


# Login
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        user = database.login_user(username, password)

        if user:
            session.clear()
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            return redirect(url_for("dashboard"))

        flash("Invalid username or password.")

    return render_template("login.html")


# Dashboard
@app.route("/dashboard")
@login_required
def dashboard():
    user_id = session["user_id"]

    total, monthly, count = database.get_summary(user_id)
    budget = database.get_budget(user_id)
    remaining = budget - monthly

    alert = ""
    if budget > 0 and monthly >= budget:
        alert = "Monthly budget exceeded!"
    elif budget > 0 and monthly >= budget * 0.8:
        alert = "Warning! 80% of your budget is used."

    return render_template(
        "dashboard.html",
        username=session["username"],
        total=total,
        monthly=monthly,
        count=count,
        budget=budget,
        remaining=remaining,
        alert=alert
    )


# Add Expense
@app.route("/add-expense", methods=["GET", "POST"])
@login_required
def add_expense():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        category = request.form.get("category", "").strip()
        amount_text = request.form.get("amount", "")
        expense_date = request.form.get("expense_date", "")

        try:
            amount = float(amount_text)
            date.fromisoformat(expense_date)

            if not title or not category or amount <= 0:
                raise ValueError

            database.add_expense(
                session["user_id"],
                title,
                category,
                amount,
                expense_date
            )

            flash("Expense added successfully!")
            return redirect(url_for("view_expense"))

        except (ValueError, TypeError):
            flash("Please enter valid expense details.")

    return render_template(
        "add_expense.html",
        today=date.today().isoformat()
    )


# View Expense
@app.route("/view-expense")
@login_required
def view_expense():
    expenses = database.get_expenses(session["user_id"])
    return render_template("view_expense.html", expenses=expenses)


# Delete Expense
@app.route("/delete-expense/<int:expense_id>", methods=["POST"])
@login_required
def delete_expense(expense_id):
    database.delete_expense(expense_id, session["user_id"])
    flash("Expense deleted successfully.")
    return redirect(url_for("view_expense"))


# Budget Report
@app.route("/budget-report", methods=["GET", "POST"])
@login_required
def budget_report():
    user_id = session["user_id"]

    if request.method == "POST":
        try:
            budget = float(request.form.get("budget", ""))
            if budget <= 0:
                raise ValueError

            database.update_budget(user_id, budget)
            flash("Budget updated successfully!")
        except (ValueError, TypeError):
            flash("Enter a valid budget amount.")

        return redirect(url_for("budget_report"))

    total, monthly, count = database.get_summary(user_id)
    budget = database.get_budget(user_id)

    return render_template(
        "budget_report.html",
        total=total,
        monthly=monthly,
        count=count,
        budget=budget,
        remaining=budget - monthly
    )


# Settings
@app.route("/settings", methods=["GET", "POST"])
@login_required
def settings():
    user_id = session["user_id"]

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip()
        new_password = request.form.get("new_password", "")

        if not username or not email:
            flash("Username and email are required.")
        elif new_password and len(new_password) < 8:
            flash("Password must have at least 8 characters.")
        else:
            if database.update_settings(user_id, username, email):
                if new_password:
                    database.change_password(user_id, new_password)

                session["username"] = username
                flash("Settings updated successfully!")
                return redirect(url_for("settings"))

            flash("Username or email already exists.")

    conn = database.get_connection()
    user = conn.execute(
        "SELECT username, email FROM users WHERE id = ?",
        (user_id,)
    ).fetchone()
    conn.close()

    return render_template("settings.html", user=user)


# Logout
@app.route("/logout", methods=["POST"])
@login_required
def logout():
    session.clear()
    flash("Logged out successfully.")
    return redirect(url_for("login"))


if __name__ == "__main__":
    database.init_db()
    app.run(debug=True)