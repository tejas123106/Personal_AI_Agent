
import sqlite3

from pathlib import Path
from datetime import datetime, timezone
from contextlib import closing


BASE_DIR = Path(__file__).resolve().parents[2]

DATA_DIR = BASE_DIR / "data"

DATA_DIR.mkdir(
    parents=True,
    exist_ok=True
)

DB_PATH = DATA_DIR / "long_term_memory.db"


def get_connection():

    connection = sqlite3.connect(
        str(DB_PATH),
        timeout=10
    )

    connection.row_factory = sqlite3.Row

    return connection


def initialize_memory_database():

    with closing(get_connection()) as connection:

        with connection:

            connection.execute("""
                CREATE TABLE IF NOT EXISTS memories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    thread_id TEXT NOT NULL,
                    category TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    UNIQUE(thread_id, category, content)
                )
            """)

            connection.execute("""
                CREATE INDEX IF NOT EXISTS
                idx_memory_thread
                ON memories(thread_id)
            """)


def save_memory(
    thread_id: str,
    content: str,
    category: str = "general"
):

    content = content.strip()

    if not content:
        raise ValueError("Memory cannot be empty.")

    if len(content) > 2000:
        raise ValueError("Memory is too long.")

    created_at = datetime.now(
        timezone.utc
    ).isoformat()

    with closing(get_connection()) as connection:

        with connection:

            cursor = connection.execute("""
                INSERT OR IGNORE INTO memories (
                    thread_id,
                    category,
                    content,
                    created_at
                )
                VALUES (?, ?, ?, ?)
            """, (
                thread_id,
                category,
                content,
                created_at
            ))

            return cursor.rowcount > 0


def get_memories(
    thread_id: str,
    limit: int = 20
):

    limit = max(1, min(limit, 100))

    with closing(get_connection()) as connection:

        rows = connection.execute("""
            SELECT *
            FROM memories
            WHERE thread_id = ?
            ORDER BY id DESC
            LIMIT ?
        """, (
            thread_id,
            limit
        )).fetchall()

        return [dict(row) for row in rows]


def search_memories(
    thread_id: str,
    keyword: str
):

    with closing(get_connection()) as connection:

        rows = connection.execute("""
            SELECT *
            FROM memories
            WHERE thread_id = ?
            AND instr(
                lower(content),
                lower(?)
            ) > 0
            ORDER BY id DESC
            LIMIT 50
        """, (
            thread_id,
            keyword
        )).fetchall()

        return [dict(row) for row in rows]


def delete_memory(
    thread_id: str,
    memory_id: int
):

    with closing(get_connection()) as connection:

        with connection:

            cursor = connection.execute("""
                DELETE FROM memories
                WHERE thread_id = ?
                AND id = ?
            """, (
                thread_id,
                memory_id
            ))

            return cursor.rowcount > 0


def clear_memories(thread_id: str):

    with closing(get_connection()) as connection:

        with connection:

            cursor = connection.execute("""
                DELETE FROM memories
                WHERE thread_id = ?
            """, (thread_id,))

            return cursor.rowcount


def count_memories(thread_id: str):

    with closing(get_connection()) as connection:

        row = connection.execute("""
            SELECT COUNT(*) AS total
            FROM memories
            WHERE thread_id = ?
        """, (thread_id,)).fetchone()

        return row["total"]


initialize_memory_database()
