import asyncio
from typing import Dict, List
from fastapi import WebSocket

class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[int, List[WebSocket]] = {}
        self.rooms: Dict[str, List[int]] = {}
        self.lock = asyncio.Lock()

    async def connect(self, websocket: WebSocket, user_id: int):
        await websocket.accept()
        async with self.lock:
            self.active_connections.setdefault(user_id, []).append(websocket)

    async def disconnect(self, websocket: WebSocket, user_id: int):
        async with self.lock:
            sockets = self.active_connections.get(user_id, [])
            if websocket in sockets:
                sockets.remove(websocket)
            if not sockets:
                self.active_connections.pop(user_id, None)

    async def broadcast_to_user(self, user_id: int, message: dict):
        for ws in list(self.active_connections.get(user_id, [])):
            try:
                await ws.send_json(message)
            except:
                pass

    async def broadcast_room(self, room_id: str, message: dict):
        user_ids = self.rooms.get(room_id, [])
        for uid in user_ids:
            await self.broadcast_to_user(uid, message)

    async def push_notification_to_user(self, user_id: int, notification: dict):
        await self.broadcast_to_user(user_id, {"type": "notification", "data": notification})

    async def join_room(self, room_id: str, user_id: int):
        async with self.lock:
            self.rooms.setdefault(room_id, [])
            if user_id not in self.rooms[room_id]:
                self.rooms[room_id].append(user_id)

    async def leave_room(self, room_id: str, user_id: int):
        async with self.lock:
            if room_id in self.rooms and user_id in self.rooms[room_id]:
                self.rooms[room_id].remove(user_id)

websocket_manager = ConnectionManager()
