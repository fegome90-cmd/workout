#!/usr/bin/env python3
import argparse
import json
import logging
import sys
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Any

from tenacity import retry, stop_after_attempt, wait_exponential

sys.path.insert(0, str(Path(__file__).parent.parent))

from scripts.db import get_connection, init_database, insert_session, insert_block, insert_exercise
from scripts.db.crud import generate_block_id, generate_detail_id, get_session_by_url
from scripts.parser import parse_post


logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


@contextmanager
def transaction(conn):
    try:
        conn.execute("BEGIN")
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
def load_raw_posts(file_path: str) -> list[dict[str, Any]]:
    with open(file_path, "r") as f:
        return json.load(f)


def process_post_to_db(conn, post: dict[str, Any], dry_run: bool = False) -> str | None:
    parsed = parse_post(post)

    if not parsed.get("blocks"):
        logger.warning(f"No blocks found in post: {post.get('permalink')}")
        return None

    reddit_url = parsed.get("reddit_url", "")

    existing = get_session_by_url(conn, reddit_url)
    if existing:
        logger.info(f"Post already processed: {reddit_url}")
        return None

    with transaction(conn):
        session_id = insert_session(
            conn,
            session_date_raw=parsed.get("session_date_raw", ""),
            session_type_raw=parsed.get("session_type_raw", "general"),
            reddit_url=reddit_url,
        )

        logger.info(f"Inserted session: {session_id}")

        for block_idx, block_data in enumerate(parsed.get("blocks", []), start=1):
            block_label = block_data.get("label", f"Block {block_idx}")
            block_type = block_data.get("type", "mixed")

            block_id = insert_block(
                conn,
                session_id=session_id,
                block_label_raw=block_label,
                block_num=block_idx,
                block_type=block_type,
            )

            exercises = block_data.get("exercises", [])
            for ex_idx, ex_data in enumerate(exercises, start=1):
                ex_data["detail_id"] = generate_detail_id(block_id, ex_idx)
                ex_data["session_id"] = session_id
                ex_data["block_id"] = block_id
                ex_data["exercise_order"] = ex_idx

                insert_exercise(conn, ex_data)

            logger.info(f"Block {block_idx}: {len(exercises)} exercises")

    return session_id


def run_pipeline(
    raw_posts_file: str,
    db_path: str,
    dry_run: bool = False,
    incremental: bool = True,
    limit: int | None = None,
) -> None:
    logger.info(f"Loading posts from {raw_posts_file}")
    posts = load_raw_posts(raw_posts_file)

    if incremental:
        conn = get_connection(db_path)
        existing = conn.execute("SELECT reddit_url FROM session_summary").fetchall()
        existing_urls = {row[0] for row in existing}
        posts = [p for p in posts if p.get("permalink") not in existing_urls]
        logger.info(f"Filtered to {len(posts)} new posts")

    if limit:
        posts = posts[:limit]

    if dry_run:
        logger.info("DRY RUN - No data will be written to database")
        for post in posts:
            parsed = parse_post(post)
            print(f"Post: {parsed.get('reddit_url')}")
            print(f"  Date: {parsed.get('session_date_raw')}")
            print(f"  Type: {parsed.get('session_type_raw')}")
            print(f"  Blocks: {len(parsed.get('blocks', []))}")
        return

    conn = get_connection(db_path)
    init_database(conn)

    processed = 0
    for post in posts:
        try:
            result = process_post_to_db(conn, post)
            if result:
                processed += 1
        except Exception as e:
            logger.error(f"Error processing post: {e}")

    logger.info(f"Processed {processed} posts")


def export_to_json(db_path: str, output_file: str) -> None:
    conn = get_connection(db_path)

    sessions = conn.execute(
        "SELECT * FROM session_summary ORDER BY session_date_raw DESC"
    ).fetchall()

    result = []
    for session in sessions:
        session_id = session["session_id"]
        blocks = conn.execute(
            "SELECT * FROM block_summary WHERE session_id = ? ORDER BY block_id", (session_id,)
        ).fetchall()

        exercises = conn.execute(
            "SELECT * FROM exercise_detail WHERE session_id = ? ORDER BY block_id, exercise_order",
            (session_id,),
        ).fetchall()

        result.append(
            {
                "session": dict(session),
                "blocks": [dict(b) for b in blocks],
                "exercises": [dict(e) for e in exercises],
            }
        )

    Path(output_file).parent.mkdir(parents=True, exist_ok=True)
    with open(output_file, "w") as f:
        json.dump(result, f, indent=2, default=str)

    logger.info(f"Exported {len(result)} sessions to {output_file}")


def main():
    parser = argparse.ArgumentParser(description="Workout Data Pipeline")
    parser.add_argument(
        "--raw-posts", default="scripts/data/raw-posts.json", help="Input JSON file"
    )
    parser.add_argument("--db", default="data/workouts.db", help="SQLite database path")
    parser.add_argument("--dry-run", action="store_true", help="Don't write to database")
    parser.add_argument(
        "--incremental", action="store_true", default=True, help="Skip existing posts"
    )
    parser.add_argument("--limit", type=int, help="Limit number of posts to process")
    parser.add_argument("--export-json", action="store_true", help="Export to JSON")
    parser.add_argument(
        "--output", default="src/data/sessions.json", help="Output JSON file for export"
    )

    args = parser.parse_args()

    if args.export_json:
        export_to_json(args.db, args.output)
    else:
        run_pipeline(
            raw_posts_file=args.raw_posts,
            db_path=args.db,
            dry_run=args.dry_run,
            incremental=args.incremental,
            limit=args.limit,
        )


if __name__ == "__main__":
    main()
