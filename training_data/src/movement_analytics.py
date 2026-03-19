"""
Movement analytics module for training data.

Provides read-only aggregations by movement_pattern:
- Count of exercises per pattern
- Total reps per pattern
- Sessions per pattern
- Simple balance analysis

NO volume load calculations (load data is incomplete per LOAD_CONTRACT.md).
"""

import sqlite3
from pathlib import Path
from typing import Any

DB_PATH = Path(__file__).parent.parent / "training.db"


def get_connection() -> sqlite3.Connection:
    """Get database connection."""
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def movement_summary(session_id: str | None = None) -> list[dict[str, Any]]:
    """Get movement pattern summary for a session or all sessions.

    Returns list of dicts with:
    - movement_pattern
    - exercise_count
    - total_reps
    - exercises (list of exercise names)
    """
    conn = get_connection()
    try:
        if session_id:
            query = """
                SELECT 
                    ee.movement_pattern,
                    COUNT(*) as exercise_count,
                    COALESCE(SUM(CAST(ee.count_raw AS REAL)), 0) as total_reps,
                    GROUP_CONCAT(DISTINCT ee.exercise_name_raw) as exercise_names
                FROM extracted_exercises ee
                JOIN extracted_sessions es ON ee.session_id = es.id
                WHERE es.session_id = ?
                GROUP BY ee.movement_pattern
                ORDER BY total_reps DESC
            """
            cursor = conn.execute(query, (session_id,))
        else:
            query = """
                SELECT 
                    ee.movement_pattern,
                    COUNT(*) as exercise_count,
                    COALESCE(SUM(CAST(ee.count_raw AS REAL)), 0) as total_reps,
                    COUNT(DISTINCT ee.exercise_name_raw) as unique_exercises,
                    GROUP_CONCAT(DISTINCT ee.exercise_name_raw) as exercise_names
                FROM extracted_exercises ee
                GROUP BY ee.movement_pattern
                ORDER BY total_reps DESC
            """
            cursor = conn.execute(query)

        results = []
        for row in cursor.fetchall():
            results.append(
                {
                    "movement_pattern": row["movement_pattern"],
                    "exercise_count": row["exercise_count"],
                    "total_reps": row["total_reps"],
                    "exercise_names": row["exercise_names"].split(",")
                    if row["exercise_names"]
                    else [],
                }
            )
        return results
    finally:
        conn.close()


def movement_balance() -> dict[str, Any]:
    """Get movement balance analysis across all sessions.

    Returns dict with:
    - patterns: list of pattern stats
    - total_exercises: total count
    - balance_status: 'balanced', 'imbalanced', 'insufficient_data'
    - warnings: list of imbalance warnings
    """
    conn = get_connection()
    try:
        query = """
            SELECT 
                ee.movement_pattern,
                COUNT(*) as exercise_count,
                COALESCE(SUM(CAST(ee.count_raw AS REAL)), 0) as total_reps,
                COUNT(DISTINCT es.session_id) as sessions_with_pattern
            FROM extracted_exercises ee
            JOIN extracted_sessions es ON ee.session_id = es.id
            WHERE ee.movement_pattern != 'unknown'
            GROUP BY ee.movement_pattern
            ORDER BY exercise_count DESC
        """
        cursor = conn.execute(query)

        patterns = []
        total_exercises = 0
        total_reps = 0
        for row in cursor.fetchall():
            patterns.append(
                {
                    "movement_pattern": row["movement_pattern"],
                    "exercise_count": row["exercise_count"],
                    "total_reps": row["total_reps"],
                    "sessions": row["sessions_with_pattern"],
                }
            )
            total_exercises += row["exercise_count"]
            total_reps += row["total_reps"]

        # Calculate balance
        warnings = []
        if total_exercises < 10:
            balance_status = "insufficient_data"
            warnings.append(
                f"Only {total_exercises} exercises - need more data for balance analysis"
            )
        else:
            balance_status = "balanced"
            for p in patterns:
                pct = (p["exercise_count"] / total_exercises) * 100
                if pct > 40:
                    balance_status = "imbalanced"
                    warnings.append(
                        f"{p['movement_pattern']} dominates with {pct:.0f}% of exercises"
                    )
                elif pct < 10 and p["exercise_count"] > 0:
                    warnings.append(
                        f"{p['movement_pattern']} underrepresented at {pct:.0f}%"
                    )

        return {
            "patterns": patterns,
            "total_exercises": total_exercises,
            "total_reps": total_reps,
            "balance_status": balance_status,
            "warnings": warnings,
        }
    finally:
        conn.close()


def sessions_with_movement(movement_pattern: str) -> list[dict[str, Any]]:
    """Get all sessions that include a specific movement pattern.

    Returns list of dicts with:
    - session_id
    - session_date
    - exercise_count
    - total_reps
    """
    conn = get_connection()
    try:
        query = """
            SELECT 
                es.session_id,
                es.session_date_raw,
                COUNT(*) as exercise_count,
                COALESCE(SUM(CAST(ee.count_raw AS REAL)), 0) as total_reps,
                GROUP_CONCAT(ee.exercise_name_raw, ', ') as exercises
            FROM extracted_exercises ee
            JOIN extracted_sessions es ON ee.session_id = es.id
            WHERE ee.movement_pattern = ?
            GROUP BY es.session_id
            ORDER BY es.session_date_raw DESC
        """
        cursor = conn.execute(query, (movement_pattern,))
        return [dict(row) for row in cursor.fetchall()]
    finally:
        conn.close()
