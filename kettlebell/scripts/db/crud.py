import hashlib
import sqlite3
from datetime import datetime
from typing import Any


def generate_session_id(reddit_url: str) -> str:
    hash_val = hashlib.sha256(reddit_url.encode()).hexdigest()[:16]
    return f"sess_{hash_val}"


def generate_block_id(session_id: str, block_num: int) -> str:
    """Generate block ID within a session."""
    return f"{session_id}_block_{block_num}"


def generate_detail_id(block_id: str, exercise_num: int) -> str:
    """Generate detail ID within a block."""
    return f"{block_id}_ex_{exercise_num}"


def insert_session(
    conn: sqlite3.Connection,
    session_date_raw: str,
    session_type_raw: str,
    reddit_url: str,
    duration_total_raw: str | None = None,
    avg_hr_raw: str | None = None,
    validation_notes: str | None = None,
) -> str:
    """Insert a session and return its ID."""
    session_id = generate_session_id(reddit_url)

    conn.execute(
        """
        INSERT OR REPLACE INTO session_summary (
            session_id, session_date_raw, session_type_raw, duration_total_raw,
            avg_hr_raw, reddit_url, validation_notes, scraped_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            session_id,
            session_date_raw,
            session_type_raw,
            duration_total_raw,
            avg_hr_raw,
            reddit_url,
            validation_notes,
            datetime.now().isoformat(),
        ),
    )
    conn.commit()
    return session_id


def insert_block(
    conn: sqlite3.Connection,
    session_id: str,
    block_label_raw: str,
    block_num: int,
    block_type: str = "main",
) -> str:
    """Insert a block within a session and return its ID."""
    block_id = generate_block_id(session_id, block_num)

    conn.execute(
        """
        INSERT OR REPLACE INTO block_summary (
            block_id, session_id, block_label_raw, block_type
        ) VALUES (?, ?, ?, ?)
        """,
        (block_id, session_id, block_label_raw, block_type),
    )
    conn.commit()
    return block_id


def insert_exercise(
    conn: sqlite3.Connection,
    exercise_data: dict[str, Any],
) -> str:
    """Insert an exercise detail and return its ID."""
    detail_id = exercise_data.get("detail_id")
    if detail_id is None:
        msg = "detail_id is required in exercise_data"
        raise ValueError(msg)

    conn.execute(
        """
        INSERT OR REPLACE INTO exercise_detail (
            detail_id, session_id, block_id, exercise_order, exercise_name_raw,
            exercise_name_canonical, confidence, movement_pattern, role_in_session,
            implement_type, load_raw, external_load_per_rep_kg, bodyweight_load_kg_raw,
            system_load_per_rep_kg, sets, reps_per_set_raw, total_reps_raw,
            total_reps_num, count_type, time_under_work_raw, volume_load_external_kg,
            volume_load_system_kg, include_in_volume_calc, performance_outcome_raw,
            notes_raw
        ) VALUES (
            :detail_id, :session_id, :block_id, :exercise_order, :exercise_name_raw,
            :exercise_name_canonical, :confidence, :movement_pattern, :role_in_session,
            :implement_type, :load_raw, :external_load_per_rep_kg, :bodyweight_load_kg_raw,
            :system_load_per_rep_kg, :sets, :reps_per_set_raw, :total_reps_raw,
            :total_reps_num, :count_type, :time_under_work_raw, :volume_load_external_kg,
            :volume_load_system_kg, :include_in_volume_calc, :performance_outcome_raw,
            :notes_raw
        )
        """,
        exercise_data,
    )
    conn.commit()
    return str(detail_id)


def get_session_by_url(conn: sqlite3.Connection, reddit_url: str) -> dict[str, Any] | None:
    """Get a session by its Reddit URL."""
    cursor = conn.execute(
        "SELECT * FROM session_summary WHERE reddit_url = ?",
        (reddit_url,),
    )
    row = cursor.fetchone()
    return dict(row) if row else None


def get_all_sessions(conn: sqlite3.Connection) -> list[dict[str, Any]]:
    """Get all sessions ordered by date."""
    cursor = conn.execute("SELECT * FROM session_summary ORDER BY session_date_raw DESC")
    return [dict(row) for row in cursor.fetchall()]


def get_blocks_by_session(conn: sqlite3.Connection, session_id: str) -> list[dict[str, Any]]:
    """Get all blocks for a session."""
    cursor = conn.execute(
        "SELECT * FROM block_summary WHERE session_id = ? ORDER BY block_id",
        (session_id,),
    )
    return [dict(row) for row in cursor.fetchall()]


def get_exercises_by_block(conn: sqlite3.Connection, block_id: str) -> list[dict[str, Any]]:
    """Get all exercises for a block."""
    cursor = conn.execute(
        "SELECT * FROM exercise_detail WHERE block_id = ? ORDER BY exercise_order",
        (block_id,),
    )
    return [dict(row) for row in cursor.fetchall()]


def get_random_exercise_by_pattern(
    conn: sqlite3.Connection, pattern: str, equipment: str | None = None
) -> dict[str, Any] | None:
    """Get a random exercise matching a movement pattern and optionally equipment."""
    query = "SELECT * FROM exercise_dictionary WHERE movement_pattern = ?"
    params = [pattern]

    if equipment:
        query += " AND equipment_type = ?"
        params.append(equipment)

    query += " ORDER BY RANDOM() LIMIT 1"

    cursor = conn.execute(query, params)
    row = cursor.fetchone()
    return dict(row) if row else None


def get_exercises_by_role(conn: sqlite3.Connection, role: str) -> list[dict[str, Any]]:
    """Helper to query exercises that might fit a 'role' like finisher or accessory."""
    if role == "finisher":
        query = "SELECT * FROM exercise_dictionary WHERE movement_pattern IN ('conditioning', 'carry', 'core_stability')"
    elif role == "accessory":
        query = "SELECT * FROM exercise_dictionary WHERE movement_pattern NOT IN ('hinge', 'squat')"
    else:
        query = "SELECT * FROM exercise_dictionary"

    cursor = conn.execute(query)
    return [dict(row) for row in cursor.fetchall()]
