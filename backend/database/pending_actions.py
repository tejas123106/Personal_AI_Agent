
import sqlite3
import json
import time
import secrets

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[2]

DB_PATH = BASE_DIR / "data" / "pending_actions.db"

DB_PATH.parent.mkdir(
    parents=True,
    exist_ok=True
)


def initialize_database():

    with sqlite3.connect(DB_PATH) as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS pending_actions (
                thread_id TEXT PRIMARY KEY,
                confirmation_code TEXT NOT NULL,
                action TEXT NOT NULL,
                payload TEXT NOT NULL,
                created_at REAL NOT NULL,
                expires_at REAL NOT NULL
            )
        """)


def save_pending_action(
    thread_id, action, payload
):

    code = secrets.token_hex(4)

    now = time.time()

    with sqlite3.connect(DB_PATH) as connection:

        connection.execute("""
            INSERT OR REPLACE INTO pending_actions
            (
                thread_id,
                confirmation_code,
                action,
                payload,
                created_at,
                expires_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            thread_id,
            code,
            action,
            json.dumps(payload),
            now,
            now + 600
        ))

    return code


def consume_pending_action(thread_id, code):

    with sqlite3.connect(DB_PATH) as connection:

        connection.execute("BEGIN IMMEDIATE")

        row = connection.execute("""
            SELECT action, payload, expires_at
            FROM pending_actions
            WHERE thread_id = ?
            AND confirmation_code = ?
        """, (thread_id, code)).fetchone()

        if not row:
            return None

        connection.execute("""
            DELETE FROM pending_actions
            WHERE thread_id = ?
            AND confirmation_code = ?
        """, (thread_id, code))

        if row[2] < time.time():
            return None

        return {
            "action": row[0],
            "payload": json.loads(row[1])
        }


def cancel_pending_action(thread_id):

    with sqlite3.connect(DB_PATH) as connection:

        cursor = connection.execute("""
            DELETE FROM pending_actions
            WHERE thread_id = ?
        """, (thread_id,))

        return cursor.rowcount > 0


initialize_database()
