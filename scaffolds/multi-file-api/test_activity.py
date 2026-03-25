"""Tests for the user activity endpoint."""

import pytest
from app import app


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_get_user_activity(client):
    resp = client.get("/api/users/1/activity")
    assert resp.status_code == 200
    data = resp.get_json()
    assert "activities" in data
    assert len(data["activities"]) == 3
    assert all(a["user_id"] == 1 for a in data["activities"])


def test_activity_structure(client):
    resp = client.get("/api/users/1/activity")
    data = resp.get_json()
    activity = data["activities"][0]
    assert "id" in activity
    assert "user_id" in activity
    assert "action" in activity
    assert "timestamp" in activity
    assert "details" in activity


def test_activity_for_user_2(client):
    resp = client.get("/api/users/2/activity")
    data = resp.get_json()
    assert len(data["activities"]) == 2


def test_activity_for_nonexistent_user(client):
    resp = client.get("/api/users/999/activity")
    assert resp.status_code == 404


def test_existing_user_endpoint_still_works(client):
    resp = client.get("/api/users/1")
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["name"] == "Alice Johnson"


def test_existing_list_endpoint_still_works(client):
    resp = client.get("/api/users")
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["total"] == 3
