import pytest
from scripts.db.connection import get_connection, init_database
from scripts.db.schema import get_create_statements, get_schema_hash


def test_create_statements_returns_list():
    statements = get_create_statements()
    assert isinstance(statements, list)
    assert len(statements) > 0


def test_schema_hash_is_deterministic():
    hash1 = get_schema_hash()
    hash2 = get_schema_hash()
    assert hash1 == hash2
    assert len(hash1) == 8


def test_init_database_creates_tables(tmp_path):
    import sqlite3

    db_path = tmp_path / "test.db"
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    init_database(conn)

    cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
    tables = [row["name"] for row in cursor.fetchall()]

    assert "session_summary" in tables
    assert "block_summary" in tables
    assert "exercise_detail" in tables


def test_indexes_created(tmp_path):
    import sqlite3

    db_path = tmp_path / "test.db"
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    init_database(conn)

    cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='index' AND name LIKE 'idx_%'")
    indexes = [row["name"] for row in cursor.fetchall()]

    assert "idx_exercise_session" in indexes
    assert "idx_exercise_block" in indexes
    assert "idx_block_session" in indexes
    assert "idx_session_date" in indexes
    assert "idx_session_url" in indexes
