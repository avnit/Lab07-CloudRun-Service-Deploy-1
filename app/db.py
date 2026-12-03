import os
import sqlite3
from typing import Optional

DB_FILE = "watchlist.db"

ITEM_COLUMNS = "id, title, url, source, created_at"

def _connect(db_path: Optional[str] = None) -> sqlite3.Connection:
    if db_path is None:
        db_path = DB_FILE
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

def _run(conn: sqlite3.Connection, query: str, params: tuple = ()) -> list:
    cursor = conn.cursor()
    cursor.execute(query, params)
    return cursor.fetchall()

def _to_item(row: sqlite3.Row) -> dict:
    return {
        "id": row["id"],
        "title": row["title"],
        "url": row["url"],
        "source": row["source"],
        "created_at": row["created_at"],
    }

def get_all_items(db_path: Optional[str] = None) -> list[dict]:
    """Return all catalog items ordered by id."""
    conn = _connect(db_path)
    try:
        rows = _run(conn, "SELECT " + ITEM_COLUMNS + " FROM items ORDER BY id")
        return [_to_item(row) for row in rows]
    finally:
        conn.close()

def search_items(source: str, db_path: Optional[str] = None) -> list[dict]:
    """Return the catalog items that come from one source (youtube, podcast, website)."""
    conn = _connect(db_path)
    try:
        # Parameterized query: the driver binds source as data, never as SQL.
        query = (
            f"SELECT {ITEM_COLUMNS} "
            "FROM items WHERE source = ? ORDER BY id"
        )
        rows = _run(conn, query, (source,))
        return [_to_item(row) for row in rows]
    finally:
        conn.close()
