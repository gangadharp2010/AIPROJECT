import json
import sqlite3
from pathlib import Path
from backend.config import DATA_DIR

DB_PATH = DATA_DIR / "claims.db"

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_conn() as conn:
        conn.execute('''
        CREATE TABLE IF NOT EXISTS claims (
            id TEXT PRIMARY KEY,
            created_at TEXT NOT NULL,
            status TEXT NOT NULL,
            claim_json TEXT NOT NULL,
            assessment_json TEXT,
            human_review_json TEXT
        )
        ''')
        conn.commit()

def save_claim(claim_id, created_at, claim):
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO claims(id, created_at, status, claim_json) VALUES (?, ?, ?, ?)",
            (claim_id, created_at, "SUBMITTED", json.dumps(claim))
        )
        conn.commit()

def save_assessment(claim_id, assessment, status):
    with get_conn() as conn:
        conn.execute(
            "UPDATE claims SET assessment_json=?, status=? WHERE id=?",
            (json.dumps(assessment), status, claim_id)
        )
        conn.commit()

def save_human_review(claim_id, review, status):
    with get_conn() as conn:
        conn.execute(
            "UPDATE claims SET human_review_json=?, status=? WHERE id=?",
            (json.dumps(review), status, claim_id)
        )
        conn.commit()

def get_claim(claim_id):
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM claims WHERE id=?", (claim_id,)).fetchone()
    if not row:
        return None
    return {
        "id": row["id"],
        "created_at": row["created_at"],
        "status": row["status"],
        "claim": json.loads(row["claim_json"]),
        "assessment": json.loads(row["assessment_json"]) if row["assessment_json"] else None,
        "human_review": json.loads(row["human_review_json"]) if row["human_review_json"] else None,
    }

def list_claims(limit=50):
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT id, created_at, status, claim_json FROM claims ORDER BY created_at DESC LIMIT ?",
            (limit,)
        ).fetchall()
    return [{
        "id": r["id"], "created_at": r["created_at"], "status": r["status"],
        "claim": json.loads(r["claim_json"])
    } for r in rows]
