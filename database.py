import sqlite3
from typing import Literal

Category = Literal["Food", "Travel", "Shopping", "Education", "Entertainment"]


def get_db():
    db = sqlite3.connect("expenses.db")
    db.row_factory = sqlite3.Row
    return db


def create_tables():
    db = get_db()
    db.executescript("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE,
        password TEXT NOT NULL,
        contact TEXT,
        role TEXT NOT NULL DEFAULT 'user');
    CREATE TABLE IF NOT EXISTS expenses(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        name TEXT NOT NULL,
        amount REAL NOT NULL,
        category TEXT NOT NULL,
        date TEXT NOT NULL);
    """)
    db.commit()
    db.close()
