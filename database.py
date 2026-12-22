import sqlite3
from datetime import date

DB_NAME = "expenses.db"


def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            category TEXT NOT NULL,
            amount REAL NOT NULL,
            expense_date TEXT NOT NULL,
            payment_method TEXT
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS settings (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            monthly_budget REAL DEFAULT 0
        )
    """)

    conn.execute("""
        INSERT OR IGNORE INTO settings (id, monthly_budget)
        VALUES (1, 0)
    """)

    conn.commit()
    conn.close()


def add_expense(title, category, amount, expense_date, payment_method):
    conn = get_connection()

    conn.execute("""
        INSERT INTO expenses
        (title, category, amount, expense_date, payment_method)
        VALUES (?, ?, ?, ?, ?)
    """, (title, category, amount, expense_date, payment_method))

    conn.commit()
    conn.close()


def get_expenses():
    conn = get_connection()

    expenses = conn.execute("""
        SELECT * FROM expenses
        ORDER BY expense_date DESC, id DESC
    """).fetchall()

    conn.close()
    return expenses


def delete_expense(expense_id):
    conn = get_connection()

    conn.execute("""
        DELETE FROM expenses WHERE id = ?
    """, (expense_id,))

    conn.commit()
    conn.close()


def get_budget():
    conn = get_connection()

    result = conn.execute("""
        SELECT monthly_budget FROM settings WHERE id = 1
    """).fetchone()

    conn.close()
    return result["monthly_budget"] if result else 0


def update_budget(amount):
    conn = get_connection()

    conn.execute("""
        UPDATE settings
        SET monthly_budget = ?
        WHERE id = 1
    """, (amount,))

    conn.commit()
    conn.close()


def get_summary():
    conn = get_connection()

    total = conn.execute("""
        SELECT COALESCE(SUM(amount), 0) FROM expenses
    """).fetchone()[0]

    monthly = conn.execute("""
        SELECT COALESCE(SUM(amount), 0)
        FROM expenses
        WHERE substr(expense_date, 1, 7) = ?
    """, (date.today().strftime("%Y-%m"),)).fetchone()[0]

    count = conn.execute("""
        SELECT COUNT(*) FROM expenses
    """).fetchone()[0]

    conn.close()

    return total, monthly, count


init_db()