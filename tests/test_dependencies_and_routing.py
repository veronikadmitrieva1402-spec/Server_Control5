import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.storage import get_storage

@pytest.fixture
def client():
    storage = get_storage()
    storage.clear()
    return TestClient(app)

def test_users_me(client):
    resp = client.get("/users/me", headers={"X-User-Id": "42", "X-User-Role": "admin"})
    assert resp.status_code == 200
    assert resp.json() == {"id": 42, "role": "admin"}

def test_users_me_missing_header(client):
    resp = client.get("/users/me")
    assert resp.status_code == 401

def test_admin_stats_regular_user(client):
    resp = client.get("/admin/stats", headers={"X-User-Id": "1", "X-User-Role": "user"})
    assert resp.status_code == 403

def test_admin_stats_admin_user(client):
    storage = get_storage()
    storage.create({"title": "t1", "priority": 3, "status": "todo"}, owner_id=1)
    storage.create({"title": "t2", "priority": 4, "status": "done"}, owner_id=2)
    resp = client.get("/admin/stats", headers={"X-User-Id": "999", "X-User-Role": "admin"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_tasks"] == 2
    assert data["by_status"]["todo"] == 1
    assert data["by_status"]["done"] == 1

def test_regular_user_cannot_delete_others_task(client):
    create = client.post("/tasks/", json={"title": "other's task", "priority": 2}, headers={"X-User-Id": "10"})
    task_id = create.json()["id"]
    resp = client.delete(f"/tasks/{task_id}", headers={"X-User-Id": "20"})
    assert resp.status_code == 404

def test_admin_can_delete_any_task(client):
    create = client.post("/tasks/", json={"title": "admin delete me", "priority": 2}, headers={"X-User-Id": "5"})
    task_id = create.json()["id"]
    resp = client.delete(f"/admin/tasks/{task_id}", headers={"X-User-Id": "999", "X-User-Role": "admin"})
    assert resp.status_code == 204
    get_resp = client.get(f"/tasks/{task_id}", headers={"X-User-Id": "5"})
    assert get_resp.status_code == 404

def test_swagger_tags():
    assert "tasks" in app.openapi()["tags"]
    assert "users" in app.openapi()["tags"]
    assert "admin" in app.openapi()["tags"]