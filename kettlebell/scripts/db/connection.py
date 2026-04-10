import logging
import os
import sqlite3
from pathlib import Path

DEFAULT_DB_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))), 
    "training_data/data/training.db"
)
logger = logging.getLogger(__name__)


def get_connection(db_path: str | None = None) -> sqlite3.Connection:
    if db_path is None:
        db_path = os.getenv("WORKOUT_DB_PATH", DEFAULT_DB_PATH)

    db_file = Path(db_path)

    try:
        db_file.parent.mkdir(parents=True, exist_ok=True)
    except OSError as e:
        logger.error(f"Failed to create database directory: {e}")
        raise

    try:
        conn = sqlite3.connect(db_file, check_same_thread=False)
    except sqlite3.OperationalError as e:
        logger.error(f"Failed to connect to database: {e}")
        raise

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
