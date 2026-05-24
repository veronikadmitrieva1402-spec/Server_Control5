from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.responses import JSONResponse
from app.routers import tasks, users, admin
from app.websocket_manager import manager
from app.schemas import WSMessage

app = FastAPI(title="Task Manager with Chat")

app.include_router(tasks.router)
app.include_router(users.router)
app.include_router(admin.router)

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.websocket("/ws/rooms/{room_id}")
async def websocket_chat(websocket: WebSocket, room_id: str, username: str = None):
    if not username or not username.strip():
        await websocket.close(code=1008, reason="username missing or empty")
        return
    username = username.strip()
    await manager.connect(room_id, username, websocket)
    try:
        while True:
            data = await websocket.receive_json()
            if "text" in data and len(data["text"]) > 300:
                await websocket.send_json({
                    "type": "error",
                    "detail": "Message is too long"
                })
                continue
            await manager.broadcast(room_id, {
                "type": "message",
                "room_id": room_id,
                "username": username,
                "text": data.get("text", "")
            })
    except WebSocketDisconnect:
        await manager.disconnect(room_id, username)

@app.get("/rooms/{room_id}/users")
async def get_room_users(room_id: str):
    users = manager.get_users(room_id)
    return {"room_id": room_id, "users": users}