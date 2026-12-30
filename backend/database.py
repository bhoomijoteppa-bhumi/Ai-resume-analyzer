"""
SQLite Database Layer — AI Resume Analyzer Using AI.

Stores:
1. `analyses` — Full history of analyzed PDF resumes with scores, matched/missing
   skills, NLP engine metadata, and serialized JSON report for instant reload.
2. `contact_messages` — Submissions from the Contact page form.
"""

from __future__ import annotations

import json
import os
import sqlite3
from datetime import datetime, timezone
from typing import Any

BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(BACKEND_DIR)
DATA_DIR = os.path.join(PROJECT_ROOT, "data")
DB_PATH = os.environ.get("DATABASE_PATH") or os.path.join(DATA_DIR, "resume_analyzer.db")


def _get_connection(db_path: str = DB_PATH) -> sqlite3.Connection:
    parent_dir = os.path.dirname(os.path.abspath(db_path))
    os.makedirs(parent_dir, exist_ok=True)
    conn = sqlite3.connect(db_path, timeout=15.0)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: str = DB_PATH) -> None:
    """Create database tables if they do not already exist."""
    with _get_connection(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS analyses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT NOT NULL,
                target_role TEXT NOT NULL,
                match_score REAL NOT NULL,
                verdict TEXT NOT NULL,
                matched_count INTEGER NOT NULL DEFAULT 0,
                missing_count INTEGER NOT NULL DEFAULT 0,
                total_skills INTEGER NOT NULL DEFAULT 0,
                cosine_similarity REAL NOT NULL DEFAULT 0.0,
                word_count INTEGER NOT NULL DEFAULT 0,
                source_type TEXT NOT NULL DEFAULT 'PDF Upload',
                extractor TEXT NOT NULL DEFAULT 'PyPDF2',
                nlp_engine TEXT NOT NULL DEFAULT '',
                report_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS contact_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                subject TEXT NOT NULL,
                message TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.commit()


def save_analysis(analysis: dict[str, Any], db_path: str = DB_PATH) -> int:
    """Persist a completed analysis report and return its new record ID."""
    meta = analysis.get("meta", {})
    breakdown = analysis.get("breakdown", {})
    engines = analysis.get("engines", {})
    created_at = datetime.now(timezone.utc).isoformat(timespec="seconds")

    with _get_connection(db_path) as conn:
        cursor = conn.execute(
            """
            INSERT INTO analyses (
                filename,
                target_role,
                match_score,
                verdict,
                matched_count,
                missing_count,
                total_skills,
                cosine_similarity,
                word_count,
                source_type,
                extractor,
                nlp_engine,
                report_json,
                created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                str(meta.get("filename", "resume.pdf")),
                str(analysis.get("target_role", "General Role")),
                float(analysis.get("match_score", 0.0)),
                str(analysis.get("verdict", "Pending")),
                int(len(analysis.get("matched_required_skills", []))),
                int(len(analysis.get("missing_required_skills", []))),
                int(len(analysis.get("detected_skills", []))),
                float(breakdown.get("raw_cosine_similarity", 0.0)),
                int(analysis.get("word_count", 0)),
                str(meta.get("source_type", "PDF Upload")),
                str(engines.get("pdf_extractor", "PyPDF2")),
                str(engines.get("similarity_engine", "TF-IDF")),
                json.dumps(analysis),
                created_at,
            ),
        )
        conn.commit()
        return int(cursor.lastrowid)


def get_recent_analyses(limit: int = 12, db_path: str = DB_PATH) -> list[dict[str, Any]]:
    """Fetch summary rows of the most recent resume analyses."""
    with _get_connection(db_path) as conn:
        rows = conn.execute(
            """
            SELECT
                id,
                filename,
                target_role,
                match_score,
                verdict,
                matched_count,
                missing_count,
                total_skills,
                cosine_similarity,
                word_count,
                source_type,
                extractor,
                nlp_engine,
                created_at
            FROM analyses
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
    return [dict(row) for row in rows]


def get_analysis_by_id(analysis_id: int, db_path: str = DB_PATH) -> dict[str, Any] | None:
    """Return a single full analysis report by ID, or None if not found."""
    with _get_connection(db_path) as conn:
        row = conn.execute(
            "SELECT id, report_json, created_at FROM analyses WHERE id = ?",
            (analysis_id,),
        ).fetchone()
    if not row:
        return None
    report = json.loads(row["report_json"])
    report["analysis_id"] = row["id"]
    report["created_at"] = row["created_at"]
    return report


def delete_analysis(analysis_id: int, db_path: str = DB_PATH) -> bool:
    """Delete a stored analysis record by ID. Returns True if a row was removed."""
    with _get_connection(db_path) as conn:
        cursor = conn.execute("DELETE FROM analyses WHERE id = ?", (analysis_id,))
        conn.commit()
        return cursor.rowcount > 0


def save_contact_message(
    name: str,
    email: str,
    subject: str,
    message: str,
    db_path: str = DB_PATH,
) -> int:
    """Save a contact form submission to SQLite and return its ID."""
    created_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with _get_connection(db_path) as conn:
        cursor = conn.execute(
            """
            INSERT INTO contact_messages (name, email, subject, message, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (name, email, subject, message, created_at),
        )
        conn.commit()
        return int(cursor.lastrowid)


def get_contact_messages(limit: int = 20, db_path: str = DB_PATH) -> list[dict[str, Any]]:
    """Retrieve recent contact messages (for verification/admin checks)."""
    with _get_connection(db_path) as conn:
        rows = conn.execute(
            """
            SELECT id, name, email, subject, message, created_at
            FROM contact_messages
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
    return [dict(row) for row in rows]


def get_dashboard_stats(db_path: str = DB_PATH) -> dict[str, Any]:
    """Return aggregate statistics displayed on the Home and About pages."""
    with _get_connection(db_path) as conn:
        row = conn.execute(
            """
            SELECT
                COUNT(*) AS total_analyses,
                COALESCE(ROUND(AVG(match_score), 1), 0.0) AS average_score,
                COALESCE(ROUND(MAX(match_score), 1), 0.0) AS highest_score
            FROM analyses
            """
        ).fetchone()
        contact_row = conn.execute(
            "SELECT COUNT(*) AS total_messages FROM contact_messages"
        ).fetchone()

    return {
        "total_analyses": int(row["total_analyses"]),
        "average_score": float(row["average_score"]),
        "highest_score": float(row["highest_score"]),
        "total_messages": int(contact_row["total_messages"]),
    }
