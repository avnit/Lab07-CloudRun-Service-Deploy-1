"""
tests/unit/test_cm_0001_security.py
Verification suite for CM-0001 SQL Injection remediation.
"""
import pytest
from app.db import search_items, ALLOWED_SOURCES


def test_benign_search_filters():
    """Verify standard legitimate queries execute correctly."""
    results = search_items(source="youtube", limit=10)
    assert isinstance(results, list)
    for item in results:
        assert item["source"] == "youtube"


@pytest.mark.parametrize("payload", [
    "' OR '1'='1",
    "youtube' OR 1=1 --",
    "'; DROP TABLE items; --",
    "' UNION SELECT null, username, password, null FROM users --",
    "admin'/*",
])
def test_sql_injection_payloads_neutralized(payload):
    """
    Verify malicious SQL injection strings in the 'source' or 'query' parameters
    are treated strictly as literal values or rejected by allowlists.
    """
    # Injected source must either return empty (allowlist rejection) or zero exploit rows
    results_source = search_items(source=payload)
    assert results_source == []

    # Injected text search must not cause query syntax errors or data leak
    results_query = search_items(query=payload)
    assert isinstance(results_query, list)


def test_pagination_bounds_and_type_safety():
    """Verify limit and offset cannot execute SQL injection via type tampering."""
    results = search_items(limit="25", offset="0")
    assert isinstance(results, list)
    assert len(results) <= 25