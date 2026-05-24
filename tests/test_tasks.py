import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.storage import get_storage

@pytest.fixture
def client():
    storage = get_storage()
    storage.clear()
    return TestClient(app)

def test_create_task_success(client):
    response = client.post(
        "/tasks/",
        json={
            "title": "Test task",
            "description": "Some desc",
            "status": "todo",
            "priority": 3
        },
        headers={"X-User-Id": "10"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Test task"
    assert data["owner_id"] == 10
    assert "id" in data

def test_create_task_title_too_short(client):
    response = client.post(
        "/tasks/",
        json={"title": "ab", "priority": 3},
        headers={"X-User-Id": "10"}
    )
    assert response.status_code == 422

def test_create_task_no_user_id(client):
    response = client.post(
        "/tasks/",
        json={"title": "Valid title", "priority": 3}
    )
    assert response.status_code == 401

def test_user_sees_only_own_tasks(client):
    client.post("/tasks/", json={"title": "Task10", "priority": 3}, headers={"X-User-Id": "10"})
    client.post("/tasks/", json={"title": "Task20", "priority": 3}, headers={"X-User-Id": "20"})
    resp = client.get("/tasks/", headers={"X-User-Id": "10"})
    tasks = resp.json()
    assert len(tasks) == 1
    assert tasks[0]["title"] == "Task10"

def test_filter_tasks_by_status_and_priority(client):
    client.post("/tasks/", json={"title": "Low priority todo", "status": "todo", "priority": 1}, headers={"X-User-Id": "1"})
    client.post("/tasks/", json={"title": "High priority in_progress", "status": "in_progress", "priority": 5}, headers={"X-User-Id": "1"})
    client.post("/tasks/", json={"title": "Medium priority todo", "status": "todo", "priority": 3}, headers={"X-User-Id": "1"})
    
    resp = client.get("/tasks/?status=todo&min_priority=3", headers={"X-User-Id": "1"})
    tasks = resp.json()
    assert len(tasks) == 1
    assert tasks[0]["title"] == "Medium priority todo"

def test_update_status_success(client):
    create = client.post("/tasks/", json={"title": "To be done", "priority": 2}, headers={"X-User-Id": "1"})
    task_id = create.json()["id"]
    resp = client.patch(f"/tasks/{task_id}/status", json={"status": "done"}, headers={"X-User-Id": "1"})
    assert resp.status_code == 200
    assert resp.json()["status"] == "done"

def test_update_status_404_other_user(client):
    create = client.post("/tasks/", json={"title": "secret", "priority": 2}, headers={"X-User-Id": "1"})
    task_id = create.json()["id"]
    resp = client.patch(f"/tasks/{task_id}/status", json={"status": "done"}, headers={"X-User-Id": "2"})
    assert resp.status_code == 404

def test_delete_task_success(client):
    create = client.post("/tasks/", json={"title": "to delete", "priority": 2}, headers={"X-User-Id": "1"})
    task_id = create.json()["id"]
    resp = client.delete(f"/tasks/{task_id}", headers={"X-User-Id": "1"})
    assert resp.status_code == 204
    get_resp = client.get(f"/tasks/{task_id}", headers={"X-User-Id": "1"})
    assert get_resp.status_code == 404