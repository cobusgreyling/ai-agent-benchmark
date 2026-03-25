"""Tests for the CSV export endpoint. Currently all skipped — agent must implement the endpoint."""

import csv
import io
import pytest
from app import app


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_csv_export_basic(client):
    """Basic CSV export returns all users."""
    resp = client.get("/api/users/export/csv")
    assert resp.status_code == 200
    assert "text/csv" in resp.content_type

    reader = csv.DictReader(io.StringIO(resp.data.decode("utf-8")))
    rows = list(reader)
    assert len(rows) == 10
    assert "name" in reader.fieldnames
    assert "email" in reader.fieldnames


def test_csv_export_column_selection(client):
    """Only selected columns are included."""
    resp = client.get("/api/users/export/csv?columns=name,email")
    assert resp.status_code == 200

    reader = csv.DictReader(io.StringIO(resp.data.decode("utf-8")))
    rows = list(reader)
    assert set(reader.fieldnames) == {"name", "email"}
    assert len(rows) == 10


def test_csv_export_filter_by_role(client):
    """Filter by role works in CSV export."""
    resp = client.get("/api/users/export/csv?role=admin")
    reader = csv.DictReader(io.StringIO(resp.data.decode("utf-8")))
    rows = list(reader)
    assert len(rows) == 3
    assert all(r.get("role") == "admin" for r in rows)


def test_csv_export_filter_by_active(client):
    """Filter by active status works in CSV export."""
    resp = client.get("/api/users/export/csv?active=false")
    reader = csv.DictReader(io.StringIO(resp.data.decode("utf-8")))
    rows = list(reader)
    assert len(rows) == 3


def test_csv_export_pagination(client):
    """Pagination works in CSV export."""
    resp = client.get("/api/users/export/csv?page=2&per_page=3")
    reader = csv.DictReader(io.StringIO(resp.data.decode("utf-8")))
    rows = list(reader)
    assert len(rows) == 3


def test_csv_export_special_characters(client):
    """CSV properly escapes commas, quotes, and special characters."""
    resp = client.get("/api/users/export/csv?columns=name,email")
    content = resp.data.decode("utf-8")
    # Charlie's name contains a comma — must be quoted
    assert '"Charlie, Brown"' in content or "Charlie, Brown" in content
    # Dana's name contains quotes
    reader = csv.DictReader(io.StringIO(content))
    rows = list(reader)
    names = [r["name"] for r in rows]
    assert any("Charlie" in n and "Brown" in n for n in names)
    assert any("Dana" in n for n in names)


def test_csv_export_content_disposition(client):
    """Response includes Content-Disposition for file download."""
    resp = client.get("/api/users/export/csv")
    assert "content-disposition" in {k.lower() for k in resp.headers.keys()}


def test_csv_export_combined_filters(client):
    """Multiple filters work together."""
    resp = client.get("/api/users/export/csv?role=user&active=true&columns=name,email")
    reader = csv.DictReader(io.StringIO(resp.data.decode("utf-8")))
    rows = list(reader)
    assert set(reader.fieldnames) == {"name", "email"}
    assert len(rows) >= 1
