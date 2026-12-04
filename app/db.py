"""
app/db.py - Secure Database Interface (CM-0001 Remediated)
"""
import sqlite3
from typing import Any, Dict, List, Optional

ALLOWED_SOURCES = {"youtube", "podcast", "web"}
DEFAULT_LIMIT = 50
MAX_LIMIT = 100


def search_items(
    source: Optional[str] = None,
    query: Optional[str] = None,
    limit: int = DEFAULT_LIMIT,
    offset: int = 0
) -> List[Dict[str, Any]]:
    """
    Safely search watchlist items using strict parameterization and input allowlists.
    Remediates CodeMender CM-0001 (CWE-89 SQL Injection).
    """
    conditions = ["1=1"]
    params: List[Any] = []

    # 1. Allowlist validation for categorical fields
    if source:
        normalized_source = source.strip().lower()
        if normalized_source not in ALLOWED_SOURCES:
            # Rejects unauthorized source values rather than evaluating
            return []
        conditions.append("source = ?")
        params.append(normalized_source)

    # 2. Parameterized wildcard pattern for text search
    if query:
        sanitized_query = query.strip()
        if sanitized_query:
            conditions.append("(title LIKE ? OR description LIKE ?)")
            wildcard = f"%{sanitized_query}%"
            params.extend([wildcard, wildcard])

    # 3. Strict integer coercion for pagination
    safe_limit = max(1, min(int(limit), MAX_LIMIT))
    safe_offset = max(0, int(offset))

    where_clause = " AND ".join(conditions)
    sql = f"""
        SELECT id, title, source, url, added_at, watched
        FROM items
        WHERE {where_clause}
        ORDER BY added_at DESC
        LIMIT ? OFFSET ?
    """
    params.extend([safe_limit, safe_offset])

    return _run_parameterized(sql, tuple(params))


def _run_parameterized(sql: str, params: tuple) -> List[Dict[str, Any]]:
    """Execute a parameterized query against the database."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(sql, params)
        columns = [col[0] for col in cursor.description] if cursor.description else []
        return [dict(zip(columns, row)) for row in cursor.fetchall()]
    finally:
        conn.close()