from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Iterable

import pandas as pd

from database.models import Incident


ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "crisislens.db"


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS incidents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                category TEXT NOT NULL,
                severity TEXT NOT NULL,
                trust_score INTEGER NOT NULL,
                summary TEXT NOT NULL,
                image_path TEXT,
                latitude REAL,
                longitude REAL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.commit()


def save_incident(incident: Incident) -> int:
    init_db()
    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO incidents (
                title, description, category, severity, trust_score, summary,
                image_path, latitude, longitude, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                incident.title,
                incident.description,
                incident.category,
                incident.severity,
                int(incident.trust_score),
                incident.summary,
                incident.image_path,
                incident.latitude,
                incident.longitude,
                incident.created_at,
            ),
        )
        conn.commit()
        return int(cursor.lastrowid)


def get_all_incidents(limit: int | None = None) -> list[Incident]:
    init_db()
    query = "SELECT * FROM incidents ORDER BY datetime(created_at) DESC, id DESC"
    params: tuple = ()
    if limit is not None:
        query += " LIMIT ?"
        params = (limit,)
    with get_connection() as conn:
        rows = conn.execute(query, params).fetchall()
    return [Incident.from_row(tuple(row)) for row in rows]


def get_incident_count() -> int:
    init_db()
    with get_connection() as conn:
        row = conn.execute("SELECT COUNT(*) AS count FROM incidents").fetchone()
    return int(row["count"]) if row else 0


def get_dashboard_stats() -> dict:
    init_db()
    with get_connection() as conn:
        total = conn.execute("SELECT COUNT(*) AS count FROM incidents").fetchone()["count"]
        critical = conn.execute(
            "SELECT COUNT(*) AS count FROM incidents WHERE severity = ?",
            ("Critical",),
        ).fetchone()["count"]
        category_rows = conn.execute(
            "SELECT category, COUNT(*) AS count FROM incidents GROUP BY category ORDER BY count DESC"
        ).fetchall()
        severity_rows = conn.execute(
            "SELECT severity, COUNT(*) AS count FROM incidents GROUP BY severity ORDER BY count DESC"
        ).fetchall()
    return {
        "total": int(total),
        "critical": int(critical),
        "categories": pd.DataFrame(category_rows, columns=["category", "count"]),
        "severities": pd.DataFrame(severity_rows, columns=["severity", "count"]),
    }


def seed_sample_incidents(samples: Iterable[Incident]) -> list[int]:
    ids: list[int] = []
    for incident in samples:
        ids.append(save_incident(incident))
    return ids
