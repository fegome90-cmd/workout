import os
from pathlib import Path
import sqlite3

DEFAULT_DB_PATH = "data/workouts.db"


def get_connection(db_path: str | None = None) -> sqlite3.Connection:
    """Get a connection to the SQLite database with WAL mode enabled."""
    if db_path is None:
        db_path = os.getenv("WORKOUT_DB_PATH", DEFAULT_DB_PATH)

    db_file = Path(db_path)
    db_file.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(db_file, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_database(conn: sqlite3.Connection) -> None:
    """Initialize database with schema tables."""
    from .schema import get_create_statements

    for statement in get_create_statements():
        conn.execute(statement)
    conn.commit()
