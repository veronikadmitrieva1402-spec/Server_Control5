import pytest
from fastapi.testclient import TestClient
from app.main import app

@pytest.fixture
def client():
    return TestClient(app)

def test_websocket_connect_valid(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        ws.send_json({"type": "message", "text": "hello"})
        data = ws.receive_json()
        assert data["type"] == "message"
        assert data["text"] == "hello"
        assert data["username"] == "alice"

def test_websocket_missing_username(client):
    with pytest.raises(Exception) as exc:
        client.websocket_connect("/ws/rooms/python")
    assert exc.value.args[0].status_code == 1008

def test_two_clients_same_room(client):
    with client.websocket_connect("/ws/rooms/test?username=alice") as ws1, \
        client.websocket_connect("/ws/rooms/test?username=bob") as ws2:
        ws1.send_json({"type": "message", "text": "hi bob"})
        data1 = ws1.receive_json()
        data2 = ws2.receive_json()
        assert data1["text"] == "hi bob"
        assert data2["text"] == "hi bob"

def test_different_rooms(client):
    with client.websocket_connect("/ws/rooms/roomA?username=alice") as wsA, \
        client.websocket_connect("/ws/rooms/roomB?username=bob") as wsB:
        wsA.send_json({"type": "message", "text": "hello A"})
        wsA.receive_json()
        with pytest.raises(Exception):
            wsB.receive_json(timeout=1)

def test_long_message_error(client):
    with client.websocket_connect("/ws/rooms/long?username=alice") as ws:
        long_text = "x" * 301
        ws.send_json({"type": "message", "text": long_text})
        error = ws.receive_json()
        assert error["type"] == "error"
        assert error["detail"] == "Message is too long"

def test_user_disappears_from_room(client):
    with client.websocket_connect("/ws/rooms/demo?username=alice"):
        pass
    response = client.get("/rooms/demo/users")
    assert response.json()["users"] == []