#!/usr/bin/env python3
"""
Integration script: Populate training_data database with Reddit-extracted workouts.

Uses reddit_parser_v2 to extract structured data and insert into:
- reddit_sources
- extracted_sessions
- extracted_blocks (now multiple blocks per session)
- extracted_exercises
"""

import json
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "kettlebell"))

from scripts.parser.reddit_parser_v2 import parse_reddit_post

TRAINING_DB = Path(__file__).parent / "training.db"


def get_db_connection():
    conn = sqlite3.connect(TRAINING_DB)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    return conn


def insert_reddit_source(conn: sqlite3.Connection, post: dict) -> int | None:
    """Insert Reddit source and return source_id."""
    author = (
        post.get("author", "") or post.get("author_username", "") or "ImportantDig1191"
    )
    date_raw = post.get("date_raw") or post.get("title", "")[:10]

    try:
        cursor = conn.execute(
            """
            INSERT OR IGNORE INTO reddit_sources 
            (source_url, source_type, author_username, post_title, post_date_raw, source_text_raw)
            VALUES (?, 'post', ?, ?, ?, ?)
            """,
            (
                post["permalink"],
                author,
                post["title"],
                date_raw,
                post.get("content", "")[:500],
            ),
        )
        conn.commit()
    except Exception as e:
        import sys as _sys

        print(
            f"WARNING: insert_reddit_source failed for {post['permalink']}: {e}",
            file=_sys.stderr,
        )

    # Always fetch by URL to get correct ID (INSERT OR IGNORE doesn't set lastrowid reliably)
    cursor = conn.execute(
        "SELECT id FROM reddit_sources WHERE source_url = ?", (post["permalink"],)
    )
    row = cursor.fetchone()
    return row["id"] if row else None


def insert_extracted_session(
    conn: sqlite3.Connection,
    source_id: int | None,
    session_id: str,
    parsed: dict,
    raw_title: str,
) -> int | None:
    """Insert extracted session and return session_db_id."""
    try:
        cursor = conn.execute(
            """
            INSERT OR IGNORE INTO extracted_sessions 
            (session_id, source_id, source_layer, source_type, session_date_raw, 
             session_date_iso, session_type_raw, title_raw, main_load_raw,
             non_training_tail, session_status, validation_notes)
            VALUES (?, ?, 'post_title', 'post', ?, ?, ?, ?, ?, ?, 'completa', 'Auto-extracted via reddit_parser_v2')
            """,
            (
                session_id,
                source_id,
                parsed["session_date_raw"],
                parsed["session_date_raw"],
                parsed["session_type_raw"],
                raw_title,
                parsed["metadata"]["main_load"],
                json.dumps(parsed["metadata"]["non_training_tail"]),
            ),
        )
        conn.commit()
        return cursor.lastrowid
    except Exception:
        # Already exists, get existing ID
        cursor = conn.execute(
            "SELECT id FROM extracted_sessions WHERE session_id = ?", (session_id,)
        )
        row = cursor.fetchone()
        return row["id"] if row else None


def insert_extracted_block(
    conn: sqlite3.Connection,
    block_id: str,
    session_db_id: int,
    block_order: int,
    block_data: dict,
) -> int | None:
    """Insert extracted block and return block_db_id."""
    try:
        cursor = conn.execute(
            """
            INSERT INTO extracted_blocks 
            (block_id, session_id, block_order, block_label_raw, block_type,
             implement_type, load_raw, count_type, count_raw)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                block_id,
                session_db_id,
                block_order,
                block_data.get("label", f"Block {block_order}"),
                block_data.get("type", "main"),
                "kettlebell_double",
                "",
                "mixed" if block_data.get("rounds") else "unknown",
                str(block_data.get("rounds", "")),
            ),
        )
        conn.commit()
        return cursor.lastrowid
    except Exception as e:
        print(f"    Warning: Could not insert block {block_id}: {e}")
        return None


def map_confidence(score: float) -> str:
    if score >= 0.8:
        return "high"
    elif score >= 0.5:
        return "medium"
    else:
        return "low"


def map_movement_pattern(exercise_name: str) -> str:
    """Map exercise name to movement_pattern.

    CONTRACT: values emitted MUST match the CHECK constraint on
    extracted_exercises.movement_pattern and exercise_dictionary.movement_pattern.

    Authoritative vocabulary:
        hinge, press_vertical, press_horizontal, squat, pull, carry,
        rotation, core_stability, conditioning, odd_object, complex_mixed, unknown

    Do NOT add values from the legacy vocab (press, push, core, cardio, mixed).
    See kettlebell/scripts/parser/exercise_normalizer.py for legacy reference.
    """
    name = exercise_name.lower()

    if any(
        x in name for x in ["clean and press", "clean & press", "turkish get-up", "tgu"]
    ):
        return "complex_mixed"
    if any(x in name for x in ["bottoms up clean", "bu clean"]):
        return "hinge"
    if any(x in name for x in ["bottoms up press", "bu press"]):
        return "press_vertical"

    if any(
        x in name
        for x in ["swing", "snatch", "clean", "deadlift", "rdl", "goodmorning"]
    ):
        return "hinge"

    # More specific press patterns first (press_horizontal before press_vertical)
    if any(
        x in name
        for x in [
            "push up",
            "push-up",
            "oapu",
            "one arm push up",
            "bench press",  # horizontal press (lying on bench)
        ]
    ):
        return "press_horizontal"

    if any(
        x in name
        for x in [
            "press",
            "jerk",
            "push press",
            "dip",
            "one arm press",
            "tricep extension",
        ]
    ):
        return "press_vertical"

    if any(
        x in name
        for x in [
            "row",
            "pull up",
            "chin up",
            "pull-up",
            "chin-up",
            "renegade",
            "shrug",  # pragmatic_approximation: shrug = scapular elevation, "pull" is closest available
        ]
    ):
        return "pull"

    if any(x in name for x in ["squat", "lunge", "cossack"]):
        return "squat"

    if any(x in name for x in ["plank", "halo", "extension", "rollout", "get-up"]):
        return "core_stability"

    if any(x in name for x in ["carry", "march", "farmers"]):
        return "carry"

    if any(x in name for x in ["windmill", "russian twist", "rotation"]):
        return "rotation"

    return "unknown"


def map_implement_type(exercise_name: str) -> str:
    """Improved implement type mapping."""
    name = exercise_name.lower()

    if "ring" in name:
        return "rings"
    if any(
        x in name
        for x in [
            "push up",
            "push-up",
            "dip",
            "plank",
            "pull up",
            "chin up",
            "pull-up",
            "chin-up",
        ]
    ):
        if "ring" not in name:
            return "bodyweight"
    if "bar" in name or "bb" in name:
        return "barbell"
    if "double" in name or name.startswith("2x"):
        return "kettlebell_double"
    return "kettlebell_single"


def insert_extracted_exercise(
    conn: sqlite3.Connection,
    detail_id: str,
    session_db_id: int,
    block_db_id: int,
    exercise_order: int,
    ex_data: dict,
) -> None:
    """Insert extracted exercise."""
    confidence = map_confidence(ex_data.get("confidence", 0.5))
    movement = map_movement_pattern(ex_data.get("exercise_name", ""))
    implement = map_implement_type(ex_data.get("exercise_name", ""))

    # Map block_hint to valid role_in_session values
    block_hint = ex_data.get("block_hint", "main")
    if block_hint == "main":
        role = "main_circuit"
    elif block_hint == "accessory":
        role = "accessory_strength"
    elif block_hint == "prep":
        role = "warmup"
    elif block_hint == "finisher":
        role = "finisher"
    else:
        role = "unknown"

    conn.execute(
        """
        INSERT INTO extracted_exercises 
        (detail_id, session_id, block_id, exercise_order, exercise_name_raw,
         exercise_name_canonical, confidence, movement_pattern, role_in_session,
         implement_type, load_raw, count_type, count_raw, notes_raw)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            detail_id,
            session_db_id,
            block_db_id,
            exercise_order,
            ex_data.get("exercise_name", ""),
            ex_data.get("canonical_name"),
            confidence,
            movement,
            role,
            implement,
            str(ex_data.get("load_kg", "")) if ex_data.get("load_kg") else "",
            "total_reps" if ex_data.get("reps") is not None else "unknown",
            str(ex_data.get("reps", "")),
            ex_data.get("raw_text", ""),
        ),
    )


def integrate_post(conn: sqlite3.Connection, post: dict, session_code: str) -> None:
    """Integrate a single Reddit post into training_data.

    Wrapped in a single transaction: either all succeeds or all rolls back.
    """
    with conn:
        # Delete existing data for this session
        cursor = conn.execute(
            "SELECT id FROM extracted_sessions WHERE session_id = ?", (session_code,)
        )
        existing = cursor.fetchone()
        if existing:
            conn.execute(
                "DELETE FROM extracted_exercises WHERE session_id = ?",
                (existing["id"],),
            )
            conn.execute(
                "DELETE FROM extracted_blocks WHERE session_id = ?", (existing["id"],)
            )
            conn.execute(
                "DELETE FROM extracted_sessions WHERE session_id = ?", (session_code,)
            )

        # Parse with v2 parser
        parsed = parse_reddit_post(post["title"], post.get("content", ""))

        # Insert reddit source
        source_id = insert_reddit_source(conn, post)
        print(f"  Source: {source_id}")

        # Insert session
        session_db_id = insert_extracted_session(
            conn, source_id, session_code, parsed, post["title"]
        )
        if not session_db_id:
            print(f"  Error: Could not insert session {session_code}")
            return
        print(f"  Session: {session_code} (DB ID: {session_db_id})")

        # Insert blocks and exercises
        for block_idx, block in enumerate(parsed.get("blocks", []), start=1):
            block_id = f"{session_code}-B{block_idx}"
            block_db_id = insert_extracted_block(
                conn, block_id, session_db_id, block_idx, block
            )
            if not block_db_id:
                continue
            print(f"    Block: {block_id} ({block.get('type', 'unknown')})")

            # Insert exercises
            for ex_idx, ex in enumerate(block.get("exercises", []), start=1):
                detail_id = f"{block_id}-E{ex_idx}"
                insert_extracted_exercise(
                    conn, detail_id, session_db_id, block_db_id, ex_idx, ex
                )
                reps = ex.get("reps", "?")
                print(
                    f"      {ex_idx}. {ex.get('exercise_name', 'Unknown')} ({reps} reps)"
                )


def main():
    golden_sessions = [
        {
            "title": "14.03.26: Return! (2x20kg) 5 Swings, 5 Cleans, 5 Press, 5 Jerks X5-100 total reps ➕(40kg) 54 Kickstand Rows➕(2x20kg) 15 Snatches➕(40kg) 4 C&P, 6 Jerks➕(20kg) 10 BU Clean & Press➕(24kg) 10 Kneeling Halos, 6 Tricep Extension➕Ring Plank/OAPU/PU",
            "permalink": "https://www.reddit.com/r/kettlebell/comments/1rtpo1s/",
            "content": "",
        },
        {
            "title": "15.03.26: Practice (2x24kg) 5 Cleans, 5 Press, 5 Jerks, 5 FSQ X5-100 total reps➕(96kg BW) Chin Up-24 total reps(100kg)5 Goodmorning & 4 Rows & 15 Shrugs➕(2x24kg) 8 Seated Press X2➕(32/40kg)6 Press, 2 Jerks➕(20kg)10 Kneeling Press, 2 BP, 2 BU Press",
            "permalink": "https://www.reddit.com/r/kettlebell/comments/1rv0bzx/",
            "content": "",
        },
        {
            "title": "16.03.26: Practice (2x24kg) 5 Swings, 5 Half Snatches, 5 Press, 5 Cleans X7-140 total reps➕(96kg BW)66 Bar Dips 2+40kg➕(101kg) 3 Picks➕(40kg)6 Snatches, 1.5 Push Press➕(24kg) 10 BU Clean & Press ➕(24kg) 14 Kneeling Clean & Press",
            "permalink": "https://www.reddit.com/r/kettlebell/comments/1rvl2a5/",
            "content": "",
        },
    ]

    session_codes = ["K002", "K003", "K004"]

    print("=" * 60)
    print("INTEGRATING REDDIT DATA WITH PARSER v3")
    print("=" * 60)

    conn = get_db_connection()

    try:
        for post, code in zip(golden_sessions, session_codes):
            print(f"\nProcessing {code}: {post['title'][:50]}...")
            integrate_post(conn, post, code)

        print("\n" + "=" * 60)
        print("INTEGRATION COMPLETE")
        print("=" * 60)

        # Show summary
        cursor = conn.execute(
            "SELECT COUNT(*) as cnt FROM extracted_sessions WHERE session_id IN ('K002', 'K003', 'K004')"
        )
        sessions = cursor.fetchone()["cnt"]

        cursor = conn.execute(
            "SELECT COUNT(*) as cnt FROM extracted_blocks WHERE session_id IN (SELECT id FROM extracted_sessions WHERE session_id IN ('K002', 'K003', 'K004'))"
        )
        blocks = cursor.fetchone()["cnt"]

        cursor = conn.execute(
            "SELECT COUNT(*) as cnt FROM extracted_exercises WHERE session_id IN (SELECT id FROM extracted_sessions WHERE session_id IN ('K002', 'K003', 'K004'))"
        )
        exercises = cursor.fetchone()["cnt"]

        print(f"Sessions: {sessions}")
        print(f"Blocks: {blocks}")
        print(f"Exercises: {exercises}")

    finally:
        conn.close()


if __name__ == "__main__":
    main()
