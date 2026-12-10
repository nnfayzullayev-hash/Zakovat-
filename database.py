"""SQLite — jamoalar saqlash."""
from __future__ import annotations

import logging
import sqlite3
from datetime import datetime
from pathlib import Path

from config import DB_PATH

log = logging.getLogger("zakovat.db")


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> sqlite3.Connection:
    db = get_connection()
    db.executescript(
        """
        CREATE TABLE IF NOT EXISTS teams (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            username TEXT,
            full_name TEXT,
            team_name TEXT NOT NULL,
            members TEXT NOT NULL,
            members_count INTEGER DEFAULT 0,
            status TEXT DEFAULT 'pending',
            created_at TEXT
        );

        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            full_name TEXT,
            created_at TEXT,
            last_active TEXT
        );
        """
    )
    db.commit()
    log.info("Database tayyor: %s", DB_PATH)
    return db


def upsert_user(
    db: sqlite3.Connection,
    user_id: int,
    username: str | None,
    full_name: str | None,
) -> None:
    now = datetime.now().isoformat(timespec="seconds")
    db.execute(
        """
        INSERT INTO users (user_id, username, full_name, created_at, last_active)
        VALUES (?, ?, ?, ?, ?)
        ON CONFLICT(user_id) DO UPDATE SET
            username=excluded.username,
            full_name=excluded.full_name,
            last_active=excluded.last_active
        """,
        (user_id, username or "", full_name or "", now, now),
    )
    db.commit()


def save_team(
    db: sqlite3.Connection,
    user_id: int,
    username: str | None,
    full_name: str | None,
    team_name: str,
    members: str,
) -> int:
    members_clean = members.strip()
    lines = [m.strip() for m in members_clean.replace(",", "\n").split("\n") if m.strip()]
    count = len(lines)
    now = datetime.now().isoformat(timespec="seconds")
    cur = db.execute(
        """
        INSERT INTO teams (user_id, username, full_name, team_name, members, members_count, status, created_at)
        VALUES (?, ?, ?, ?, ?, ?, 'pending', ?)
        """,
        (user_id, username or "", full_name or "", team_name.strip(), members_clean, count, now),
    )
    db.commit()
    return cur.lastrowid or 0


def get_all_teams(db: sqlite3.Connection) -> list[dict]:
    rows = db.execute("SELECT * FROM teams ORDER BY id ASC").fetchall()
    return [dict(r) for r in rows]


def get_team_count(db: sqlite3.Connection) -> int:
    row = db.execute("SELECT COUNT(*) AS c FROM teams").fetchone()
    return int(row["c"]) if row else 0
