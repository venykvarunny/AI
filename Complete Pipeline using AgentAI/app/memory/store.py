"""
SQLite-backed memory store for task history and LangGraph checkpointing.
"""
from __future__ import annotations

import json
import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from typing import Any, Optional

DB_PATH = os.getenv("DB_PATH", "agentops.db")


async def init_db() -> None:
    """Create tables if they don't exist."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS tasks (
            task_id     TEXT PRIMARY KEY,
            task_type   TEXT NOT NULL,
            content     TEXT NOT NULL,
            context     TEXT,
            status      TEXT NOT NULL DEFAULT 'running',
            result      TEXT,
            steps       TEXT DEFAULT '[]',
            error       TEXT,
            created_at  TEXT NOT NULL,
            completed_at TEXT
        );

        CREATE TABLE IF NOT EXISTS memory (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            task_type   TEXT NOT NULL,
            key         TEXT NOT NULL,
            value       TEXT NOT NULL,
            created_at  TEXT NOT NULL
        );
    """)
    conn.commit()
    conn.close()


@contextmanager
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def save_task(task_id: str, task_type: str, content: str, context: Optional[str]) -> None:
    with get_db() as conn:
        conn.execute(
            """INSERT OR REPLACE INTO tasks
               (task_id, task_type, content, context, status, created_at)
               VALUES (?, ?, ?, ?, 'running', ?)""",
            (task_id, task_type, content, context, datetime.utcnow().isoformat()),
        )
        conn.commit()


def update_task(
    task_id: str,
    status: str,
    result: Optional[str] = None,
    steps: Optional[list] = None,
    error: Optional[str] = None,
) -> None:
    with get_db() as conn:
        completed_at = datetime.utcnow().isoformat() if status != "running" else None
        conn.execute(
            """UPDATE tasks SET status=?, result=?, steps=?, error=?, completed_at=?
               WHERE task_id=?""",
            (
                status,
                result,
                json.dumps(steps or []),
                error,
                completed_at,
                task_id,
            ),
        )
        conn.commit()


def get_task(task_id: str) -> Optional[dict]:
    with get_db() as conn:
        row = conn.execute("SELECT * FROM tasks WHERE task_id=?", (task_id,)).fetchone()
        if row:
            d = dict(row)
            d["steps"] = json.loads(d.get("steps") or "[]")
            return d
    return None


def list_tasks(limit: int = 50) -> list[dict]:
    with get_db() as conn:
        rows = conn.execute(
            "SELECT * FROM tasks ORDER BY created_at DESC LIMIT ?", (limit,)
        ).fetchall()
        result = []
        for row in rows:
            d = dict(row)
            d["steps"] = json.loads(d.get("steps") or "[]")
            result.append(d)
        return result


def store_memory(task_type: str, key: str, value: str) -> None:
    """Store a reusable memory item for a given task type."""
    with get_db() as conn:
        conn.execute(
            "INSERT INTO memory (task_type, key, value, created_at) VALUES (?, ?, ?, ?)",
            (task_type, key, value, datetime.utcnow().isoformat()),
        )
        conn.commit()


def recall_memory(task_type: str, limit: int = 5) -> list[dict]:
    """Retrieve recent memory items for a given task type."""
    with get_db() as conn:
        rows = conn.execute(
            "SELECT key, value FROM memory WHERE task_type=? ORDER BY created_at DESC LIMIT ?",
            (task_type, limit),
        ).fetchall()
        return [dict(r) for r in rows]
