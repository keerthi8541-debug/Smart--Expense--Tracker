import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import date

DB_NAME = "expenses.db"


def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            monthly_budget REAL DEFAULT 0
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            category TEXT NOT NULL,
            amount REAL NOT NULL,
            expense_date TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id)
                ON DELETE CASCADE
        )
    """)

    conn.commit()
    conn.close()


def register_user(username, email, password):
    conn = get_connection()

    try:
        hashed_password = generate_password_hash(password)

        conn.execute("""
            INSERT INTO users (username, email, password)
            VALUES (?, ?, ?)
        """, (username, email, hashed_password))

        conn.commit()
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        conn.close()


def login_user(username, password):
    conn = get_connection()

    user = conn.execute("""
        SELECT * FROM users WHERE username = ?
    """, (username,)).fetchone()

    conn.close()

    if user and check_password_hash(user["password"], password):
        return user

    return None


def add_expense(user_id, title, category, amount, expense_date):
    conn = get_connection()

    conn.execute("""
        INSERT INTO expenses
        (user_id, title, category, amount, expense_date)
        VALUES (?, ?, ?, ?, ?)
    """, (user_id, title, category, amount, expense_date))

    conn.commit()
    conn.close()


def get_expenses(user_id):
    conn = get_connection()

    rows = conn.execute("""
        SELECT * FROM expenses
        WHERE user_id = ?
        ORDER BY expense_date DESC, id DESC
    """, (user_id,)).fetchall()

    conn.close()
    return rows


def delete_expense(expense_id, user_id):
    conn = get_connection()

    conn.execute("""
        DELETE FROM expenses
        WHERE id = ? AND user_id = ?
    """, (expense_id, user_id))

    conn.commit()
    conn.close()


def get_summary(user_id):
    conn = get_connection()
    current_month = date.today().strftime("%Y-%m")

    total = conn.execute("""
        SELECT COALESCE(SUM(amount), 0)
        FROM expenses WHERE user_id = ?
    """, (user_id,)).fetchone()[0]

    monthly = conn.execute("""
        SELECT COALESCE(SUM(amount), 0)
        FROM expenses
        WHERE user_id = ?
        AND substr(expense_date, 1, 7) = ?
    """, (user_id, current_month)).fetchone()[0]

    count = conn.execute("""
        SELECT COUNT(*) FROM expenses
        WHERE user_id = ?
    """, (user_id,)).fetchone()[0]

    conn.close()
    return total, monthly, count


def get_budget(user_id):
    conn = get_connection()

    row = conn.execute("""
        SELECT monthly_budget FROM users WHERE id = ?
    """, (user_id,)).fetchone()

    conn.close()
    return row["monthly_budget"] if row else 0


def update_budget(user_id, amount):
    conn = get_connection()

    conn.execute("""
        UPDATE users
        SET monthly_budget = ?
        WHERE id = ?
    """, (amount, user_id))

    conn.commit()
    conn.close()


def update_settings(user_id, username, email):
    conn = get_connection()

    try:
        conn.execute("""
            UPDATE users
            SET username = ?, email = ?
            WHERE id = ?
        """, (username, email, user_id))

        conn.commit()
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        conn.close()


def change_password(user_id, new_password):
    conn = get_connection()

    hashed = generate_password_hash(new_password)

    conn.execute("""
        UPDATE users SET password = ?
        WHERE id = ?
    """, (hashed, user_id))

    conn.commit()
    conn.close()


init_db()