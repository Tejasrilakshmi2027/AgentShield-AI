import sqlite3
from datetime import datetime

from backend.config import DB_PATH


def create_table():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS scans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            scan_type TEXT,
            input_text TEXT,
            risk_score INTEGER,
            risk_level TEXT,
            detailed_label TEXT,
            threats TEXT,
            action TEXT,
            recommendations TEXT,
            explanation TEXT,
            confidence INTEGER,
            mode TEXT,
            created_at TEXT
        )
    """)

    conn.commit()
    conn.close()


def ensure_columns():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("PRAGMA table_info(scans)")
    existing_columns = [column[1] for column in cursor.fetchall()]

    required_columns = {
        "detailed_label": "TEXT",
        "mode": "TEXT",
        "confidence": "INTEGER",
        "explanation": "TEXT"
    }

    for column_name, column_type in required_columns.items():
        if column_name not in existing_columns:
            cursor.execute(f"ALTER TABLE scans ADD COLUMN {column_name} {column_type}")

    conn.commit()
    conn.close()


def init_db():
    create_table()
    ensure_columns()


def save_scan(input_text, result):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO scans (
            scan_type,
            input_text,
            risk_score,
            risk_level,
            detailed_label,
            threats,
            action,
            recommendations,
            explanation,
            confidence,
            mode,
            created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        result.get("scan_type", ""),
        input_text,
        result.get("risk_score", 0),
        result.get("risk_level", ""),
        result.get("detailed_label", "unknown"),
        result.get("threats", ""),
        result.get("action", ""),
        result.get("recommendations", ""),
        result.get("explanation", ""),
        result.get("confidence", 0),
        result.get("mode", "Local Multi-Label ML Risk Classifier"),
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))

    conn.commit()
    conn.close()


def fetch_scans():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            scan_type,
            input_text,
            risk_score,
            risk_level,
            detailed_label,
            threats,
            action,
            recommendations,
            explanation,
            confidence,
            mode,
            created_at
        FROM scans
        ORDER BY id DESC
    """)

    rows = cursor.fetchall()
    conn.close()
    return rows


def clear_scans():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM scans")
    conn.commit()
    conn.close()