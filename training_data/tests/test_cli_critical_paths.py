"""
Minimal tests for training_cli critical paths.
Covers patch-dedup-5 requirements: context manager and rollback behaviour.
"""

import sqlite3
from pathlib import Path
from unittest.mock import patch

import pytest
import typer


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def make_db(path: Path) -> None:
    """Create a minimal in-memory-style DB at path for tests."""
    conn = sqlite3.connect(path)
    conn.execute("PRAGMA foreign_keys=ON")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS training_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            day_template_id INTEGER,
            week_template_id INTEGER,
            energy_level INTEGER DEFAULT 3,
            notes TEXT
        )
    """)
    conn.commit()
    conn.close()


# ---------------------------------------------------------------------------
# Context Manager Tests (patch-dedup-5: minimal tests per critical path)
# ---------------------------------------------------------------------------


class TestGetConnection:
    def test_yields_connection(self, tmp_path):
        db_path = tmp_path / "test.db"
        make_db(db_path)

        with patch("src.cli.DB_PATH", db_path):
            from src.cli import get_connection

            with get_connection() as conn:
                assert conn is not None
                row = conn.execute("SELECT 1 AS val").fetchone()
                assert row["val"] == 1  # row_factory == Row

    def test_connection_closed_after_context(self, tmp_path):
        db_path = tmp_path / "test.db"
        make_db(db_path)

        with patch("src.cli.DB_PATH", db_path):
            from src.cli import get_connection

            with get_connection() as conn:
                captured = conn

        # After __exit__ the connection should be closed
        with pytest.raises(Exception):
            captured.execute("SELECT 1")


class TestGetTransaction:
    def test_commits_on_success(self, tmp_path):
        db_path = tmp_path / "test.db"
        make_db(db_path)

        with patch("src.cli.DB_PATH", db_path):
            from src.cli import get_transaction

            with get_transaction() as conn:
                conn.execute(
                    "INSERT INTO training_sessions (date, energy_level) VALUES (?, ?)",
                    ("2026-01-01", 3),
                )

        # Verify the row persisted
        conn2 = sqlite3.connect(db_path)
        row = conn2.execute("SELECT COUNT(*) AS n FROM training_sessions").fetchone()
        assert row[0] == 1
        conn2.close()

    def test_rolls_back_on_exception(self, tmp_path):
        db_path = tmp_path / "test.db"
        make_db(db_path)

        with patch("src.cli.DB_PATH", db_path):
            from src.cli import get_transaction

            with pytest.raises(ValueError):
                with get_transaction() as conn:
                    conn.execute(
                        "INSERT INTO training_sessions (date, energy_level) VALUES (?, ?)",
                        ("2026-01-02", 4),
                    )
                    raise ValueError("simulated error mid-transaction")

        # Row must NOT have been committed
        conn2 = sqlite3.connect(db_path)
        row = conn2.execute("SELECT COUNT(*) AS n FROM training_sessions").fetchone()
        assert row[0] == 0
        conn2.close()


# ---------------------------------------------------------------------------
# Validation Tests
# ---------------------------------------------------------------------------


class TestValidateDayNumber:
    def test_valid_range(self):
        from src.cli import validate_day_number

        for d in range(1, 8):
            validate_day_number(d)  # should not raise

    def test_zero_raises(self):
        from src.cli import validate_day_number

        # typer is mocked in conftest - just verify an exception is raised
        with pytest.raises(Exception):
            validate_day_number(0)

    def test_eight_raises(self):
        from src.cli import validate_day_number

        with pytest.raises(Exception):
            validate_day_number(8)
