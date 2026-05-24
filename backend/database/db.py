import sqlite3
import json
from config import Config


def get_connection():
    conn = sqlite3.connect(Config.DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS analyses (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            ticker      TEXT NOT NULL,
            score       REAL NOT NULL,
            label       TEXT NOT NULL,
            trend       TEXT NOT NULL,
            confidence  REAL NOT NULL,
            news_count  INTEGER NOT NULL,
            positive    INTEGER NOT NULL DEFAULT 0,
            negative    INTEGER NOT NULL DEFAULT 0,
            neutral     INTEGER NOT NULL DEFAULT 0,
            news_json   TEXT,
            created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()
    print("[DB] Database initialized.")


def save_analysis(data: dict) -> int:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO analyses
            (ticker, score, label, trend, confidence, news_count, positive, negative, neutral, news_json)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        data["ticker"],
        data["score"],
        data["label"],
        data["trend"],
        data["confidence"],
        data["news_count"],
        data["positive"],
        data["negative"],
        data["neutral"],
        json.dumps(data.get("news", []), ensure_ascii=False),
    ))
    row_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return row_id


def list_analyses(limit: int = 20) -> list:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM analyses ORDER BY created_at DESC LIMIT ?", (limit,)
    )
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    for r in rows:
        r["news"] = json.loads(r.pop("news_json") or "[]")
    return rows


def get_analysis(analysis_id: int) -> dict | None:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM analyses WHERE id = ?", (analysis_id,))
    row = cursor.fetchone()
    conn.close()
    if not row:
        return None
    data = dict(row)
    data["news"] = json.loads(data.pop("news_json") or "[]")
    return data


def delete_analysis(analysis_id: int) -> bool:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM analyses WHERE id = ?", (analysis_id,))
    affected = cursor.rowcount
    conn.commit()
    conn.close()
    return affected > 0


def get_stats() -> dict:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) as total FROM analyses")
    total = cursor.fetchone()["total"]
    cursor.execute("SELECT ticker, COUNT(*) as cnt FROM analyses GROUP BY ticker ORDER BY cnt DESC LIMIT 5")
    top_tickers = [dict(r) for r in cursor.fetchall()]
    cursor.execute("SELECT label, COUNT(*) as cnt FROM analyses GROUP BY label")
    label_dist = {r["label"]: r["cnt"] for r in cursor.fetchall()}
    cursor.execute("SELECT AVG(score) as avg_score FROM analyses")
    avg = cursor.fetchone()["avg_score"] or 0.0
    conn.close()
    return {
        "total_analyses": total,
        "top_tickers": top_tickers,
        "label_distribution": label_dist,
        "average_score": round(avg, 4),
    }
