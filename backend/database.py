import sqlite3
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any

DB_PATH = Path(__file__).resolve().parent / "history.db"

def init_db():
    """Initialize the database and create the history table if it doesn't exist."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            original_path TEXT NOT NULL,
            result_path TEXT,
            status TEXT DEFAULT 'completed'
        )
    ''')
    
    # Check if 'status' column exists (migration for existing db)
    cursor.execute("PRAGMA table_info(history)")
    columns = [info[1] for info in cursor.fetchall()]
    
    if 'status' not in columns:
        print("Migrating database: adding status column...")
        cursor.execute("ALTER TABLE history ADD COLUMN status TEXT DEFAULT 'completed'")
        
    if 'original_thumb_path' not in columns:
        print("Migrating database: adding thumbnail columns...")
        cursor.execute("ALTER TABLE history ADD COLUMN original_thumb_path TEXT")
        cursor.execute("ALTER TABLE history ADD COLUMN result_thumb_path TEXT")

    conn.commit()
    conn.close()

def add_entry(original_path: str, result_path: str = None, status: str = 'processing', original_thumb_path: str = None) -> int:
    """Add a new entry to the history."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    # Handle None for result_path (legacy db compatibility)
    if result_path is None:
        result_path = ""
        
    timestamp = datetime.now().isoformat()
    cursor.execute('''
        INSERT INTO history (timestamp, original_path, result_path, status, original_thumb_path)
        VALUES (?, ?, ?, ?, ?)
    ''', (timestamp, original_path, result_path, status, original_thumb_path))
    new_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return new_id

def update_entry(entry_id: int, result_path: str, status: str, result_thumb_path: str = None):
    """Update an entry with result path and status."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE history 
        SET result_path = ?, status = ?, result_thumb_path = ?
        WHERE id = ?
    ''', (result_path, status, result_thumb_path, entry_id))
    conn.commit()
    conn.close()

def get_history() -> List[Dict[str, Any]]:
    """Retrieve all history entries, ordered by newest first."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM history ORDER BY id DESC LIMIT 50')
    rows = cursor.fetchall()
    
    history = []
    for row in rows:
        history.append({
            "id": row["id"],
            "timestamp": row["timestamp"],
            "original_path": row["original_path"],
            "result_path": row["result_path"],
            "status": row["status"],
            "original_thumb_path": row["original_thumb_path"] if "original_thumb_path" in row.keys() else None,
            "result_thumb_path": row["result_thumb_path"] if "result_thumb_path" in row.keys() else None
        })
    conn.close()
    return history
