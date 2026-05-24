from typing import Dict, Set
from fastapi import WebSocket
from fastapi import WebSocketDisconnect

class RoomManager:
    def __init__(self):
        self._rooms: Dict[str, Dict[str, WebSocket]] = {}

    async def connect(self, room_id: str, username: str, websocket: WebSocket):
        await websocket.accept()
        if room_id not in self._rooms:
            self._rooms[room_id] = {}
        self._rooms[room_id][username] = websocket
        await self.broadcast(room_id, {
            "type": "system",
            "message": f"{username} joined the room"
        })

    async def disconnect(self, room_id: str, username: str):
        if room_id in self._rooms:
            if username in self._rooms[room_id]:
                del self._rooms[room_id][username]
                # Уведомление
                await self.broadcast(room_id, {
                    "type": "system",
                    "message": f"{username} left the room"
                })
            if not self._rooms[room_id]:
                del self._rooms[room_id]

    async def broadcast(self, room_id: str, payload: dict, exclude_username: str = None):
        if room_id not in self._rooms:
            return
        for username, ws in self._rooms[room_id].items():
            if exclude_username and username == exclude_username:
                continue
            try:
                await ws.send_json(payload)
            except:
                pass

    def get_users(self, room_id: str) -> list:
        if room_id not in self._rooms:
            return []
        return list(self._rooms[room_id].keys())

manager = RoomManager()