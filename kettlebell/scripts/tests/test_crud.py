import sqlite3

import pytest
from scripts.db import (
    generate_session_id,
    get_all_sessions,
    get_blocks_by_session,
    get_connection,
    get_exercises_by_block,
    get_session_by_url,
    init_database,
    insert_block,
    insert_exercise,
    insert_session,
)


@pytest.fixture
def db_conn(tmp_path):
    db_path = tmp_path / "test.db"
    conn = get_connection(str(db_path))
    init_database(conn)
    yield conn
    conn.close()


class TestSessionCRUD:
    def test_insert_session(self, db_conn):
        session_id = insert_session(
            db_conn,
            session_date_raw="2024-03-17",
            session_type_raw="strength",
            reddit_url="https://reddit.com/r/kettlebell/comments/abc123",
        )

        assert session_id is not None
        assert session_id.startswith("sess_")

    def test_get_session_by_url(self, db_conn):
        reddit_url = "https://reddit.com/r/kettlebell/comments/test456"
        insert_session(
            db_conn,
            session_date_raw="2024-03-18",
            session_type_raw="conditioning",
            reddit_url=reddit_url,
        )

        session = get_session_by_url(db_conn, reddit_url)

        assert session is not None
        assert session["reddit_url"] == reddit_url
        assert session["session_type_raw"] == "conditioning"

    def test_get_session_by_url_not_found(self, db_conn):
        session = get_session_by_url(db_conn, "https://reddit.com/nonexistent")
        assert session is None

    def test_get_all_sessions_ordered_by_date(self, db_conn):
        insert_session(db_conn, "2024-03-15", "general", "https://reddit.com/1")
        insert_session(db_conn, "2024-03-17", "general", "https://reddit.com/2")
        insert_session(db_conn, "2024-03-16", "general", "https://reddit.com/3")

        sessions = get_all_sessions(db_conn)

        assert len(sessions) == 3
        dates = [s["session_date_raw"] for s in sessions]
        assert dates == ["2024-03-17", "2024-03-16", "2024-03-15"]

    def test_insert_session_duplicate_url_replaces(self, db_conn):
        reddit_url = "https://reddit.com/r/test"

        insert_session(
            db_conn,
            session_date_raw="2024-03-17",
            session_type_raw="strength",
            reddit_url=reddit_url,
        )

        insert_session(
            db_conn,
            session_date_raw="2024-03-18",
            session_type_raw="conditioning",
            reddit_url=reddit_url,
        )

        session = get_session_by_url(db_conn, reddit_url)
        assert session is not None
        assert session["session_type_raw"] == "conditioning"


class TestBlockCRUD:
    def test_insert_block(self, db_conn):
        session_id = insert_session(db_conn, "2024-03-17", "general", "https://reddit.com/1")

        block_id = insert_block(
            db_conn,
            session_id=session_id,
            block_label_raw="Main Circuit",
            block_num=1,
            block_type="main",
        )

        assert block_id is not None
        assert block_id.startswith(session_id)
        assert "block_1" in block_id

    def test_get_blocks_by_session(self, db_conn):
        session_id = insert_session(db_conn, "2024-03-17", "general", "https://reddit.com/1")

        insert_block(db_conn, session_id, "Block A", 1, "main")
        insert_block(db_conn, session_id, "Block B", 2, "accessory")

        blocks = get_blocks_by_session(db_conn, session_id)

        assert len(blocks) == 2
        assert blocks[0]["block_label_raw"] == "Block A"
        assert blocks[1]["block_label_raw"] == "Block B"

    def test_block_foreign_key_constraint(self, db_conn):
        with pytest.raises(sqlite3.IntegrityError):
            insert_block(
                db_conn,
                session_id="nonexistent_session",
                block_label_raw="Orphan Block",
                block_num=1,
                block_type="main",
            )


class TestExerciseCRUD:
    def test_insert_exercise(self, db_conn):
        session_id = insert_session(db_conn, "2024-03-17", "general", "https://reddit.com/1")
        block_id = insert_block(db_conn, session_id, "Main", 1, "main")

        exercise_data = {
            "detail_id": f"{block_id}_ex_1",
            "session_id": session_id,
            "block_id": block_id,
            "exercise_order": 1,
            "exercise_name_raw": "Clean and Press",
            "exercise_name_canonical": "clean and press",
            "confidence": "high",
            "movement_pattern": "mixed",
            "role_in_session": "main_circuit",
            "implement_type": "kettlebell_single",
            "load_raw": "20kg",
            "external_load_per_rep_kg": 20.0,
            "bodyweight_load_kg_raw": None,
            "system_load_per_rep_kg": 20.0,
            "sets": 3,
            "reps_per_set_raw": "10",
            "total_reps_raw": "30",
            "total_reps_num": 30.0,
            "count_type": "total_reps",
            "time_under_work_raw": None,
            "volume_load_external_kg": 600.0,
            "volume_load_system_kg": 600.0,
            "include_in_volume_calc": 1,
            "performance_outcome_raw": None,
            "notes_raw": None,
        }

        detail_id = insert_exercise(db_conn, exercise_data)

        assert detail_id == exercise_data["detail_id"]

    def test_get_exercises_by_block(self, db_conn):
        session_id = insert_session(db_conn, "2024-03-17", "general", "https://reddit.com/1")
        block_id = insert_block(db_conn, session_id, "Main", 1, "main")

        for i in range(3):
            exercise_data = {
                "detail_id": f"{block_id}_ex_{i + 1}",
                "session_id": session_id,
                "block_id": block_id,
                "exercise_order": i + 1,
                "exercise_name_raw": f"Exercise {i + 1}",
                "exercise_name_canonical": f"exercise_{i + 1}",
                "confidence": "high",
                "movement_pattern": "hinge",
                "role_in_session": "main_circuit",
                "implement_type": "kettlebell_single",
                "load_raw": None,
                "external_load_per_rep_kg": None,
                "bodyweight_load_kg_raw": None,
                "system_load_per_rep_kg": None,
                "sets": None,
                "reps_per_set_raw": None,
                "total_reps_raw": None,
                "total_reps_num": None,
                "count_type": "total_reps",
                "time_under_work_raw": None,
                "volume_load_external_kg": None,
                "volume_load_system_kg": None,
                "include_in_volume_calc": 1,
                "performance_outcome_raw": None,
                "notes_raw": None,
            }
            insert_exercise(db_conn, exercise_data)

        exercises = get_exercises_by_block(db_conn, block_id)

        assert len(exercises) == 3
        assert exercises[0]["exercise_order"] == 1
        assert exercises[1]["exercise_order"] == 2
        assert exercises[2]["exercise_order"] == 3


class TestIDGeneration:
    def test_generate_session_id_deterministic(self):
        url1 = "https://reddit.com/r/test/comments/abc123"
        url2 = "https://reddit.com/r/test/comments/abc123"

        id1 = generate_session_id(url1)
        id2 = generate_session_id(url2)

        assert id1 == id2
        assert id1.startswith("sess_")
        assert len(id1) == 21

    def test_generate_session_id_different_urls(self):
        id1 = generate_session_id("https://reddit.com/1")
        id2 = generate_session_id("https://reddit.com/2")

        assert id1 != id2


class TestTransactionRollback:
    def test_transaction_rollback_on_error(self, db_conn):
        session_id = insert_session(db_conn, "2024-03-17", "general", "https://reddit.com/1")
        block_id = insert_block(db_conn, session_id, "Main", 1, "main")

        initial_exercises = get_exercises_by_block(db_conn, block_id)
        assert len(initial_exercises) == 0

        invalid_exercise = {
            "detail_id": f"{block_id}_ex_1",
            "session_id": session_id,
            "block_id": block_id,
            "exercise_order": 1,
        }

        with pytest.raises((ValueError, sqlite3.ProgrammingError)):
            insert_exercise(db_conn, invalid_exercise)

        exercises_after = get_exercises_by_block(db_conn, block_id)
        assert len(exercises_after) == 0
