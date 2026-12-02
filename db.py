"""Persistence layer: the only module that talks to SQLite."""

import sqlite3
from datetime import datetime
from typing import List, Optional

from habit import Habit

DEFAULT_DB = "main.db"


def get_db(name: str = DEFAULT_DB) -> sqlite3.Connection:
    """Open (or create) a SQLite database and make sure the tables exist.

    Args:
        name: File name of the database, or ":memory:" for a temporary one.

    Returns:
        An open sqlite3 connection.
    """
    db = sqlite3.connect(name)
    db.execute("PRAGMA foreign_keys = ON")
    create_tables(db)
    return db


def create_tables(db: sqlite3.Connection) -> None:
    """Create the `habits` and `completions` tables if they do not exist yet."""
    db.executescript(
        """
        CREATE TABLE IF NOT EXISTS habits (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT NOT NULL UNIQUE,
            description TEXT,
            periodicity TEXT NOT NULL CHECK (periodicity IN ('daily', 'weekly')),
            created_at  TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS completions (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            habit_id     INTEGER NOT NULL REFERENCES habits(id) ON DELETE CASCADE,
            completed_at TEXT NOT NULL
        );
        """
    )
    db.commit()


def add_habit(db: sqlite3.Connection, habit: Habit) -> int:
    """Insert a habit and its completions; return the new habit id.

    Raises:
        ValueError: if a habit with the same name already exists.
    """
    try:
        cur = db.execute(
            "INSERT INTO habits (name, description, periodicity, created_at) VALUES (?, ?, ?, ?)",
            (habit.name, habit.description, habit.periodicity, habit.created_at.isoformat()),
        )
    except sqlite3.IntegrityError:
        raise ValueError(f"A habit called {habit.name!r} already exists.")
    habit_id = cur.lastrowid
    db.executemany(
        "INSERT INTO completions (habit_id, completed_at) VALUES (?, ?)",
        [(habit_id, c.isoformat()) for c in habit.completions],
    )
    db.commit()
    return habit_id


def add_completion(db: sqlite3.Connection, habit_id: int, when: datetime) -> None:
    """Store one check-off for the habit with id `habit_id`."""
    db.execute(
        "INSERT INTO completions (habit_id, completed_at) VALUES (?, ?)",
        (habit_id, when.isoformat()),
    )
    db.commit()


def delete_habit(db: sqlite3.Connection, habit_id: int) -> None:
    """Delete a habit; its completions are removed by ON DELETE CASCADE."""
    db.execute("DELETE FROM habits WHERE id = ?", (habit_id,))
    db.commit()


def load_habits(db: sqlite3.Connection) -> List[Habit]:
    """Load every habit with its completions, ordered by name."""
    rows = db.execute(
        "SELECT id, name, description, periodicity, created_at FROM habits ORDER BY name"
    ).fetchall()
    return [
        Habit(
            name=name,
            description=description,
            periodicity=periodicity,
            created_at=datetime.fromisoformat(created_at),
            completions=[
                datetime.fromisoformat(r[0])
                for r in db.execute(
                    "SELECT completed_at FROM completions WHERE habit_id = ?", (habit_id,)
                )
            ],
            id=habit_id,
        )
        for habit_id, name, description, periodicity, created_at in rows
    ]


def find_habit(db: sqlite3.Connection, name: str) -> Optional[Habit]:
    """Return the habit with this name, or None if there is none."""
    return next((h for h in load_habits(db) if h.name == name), None)
