from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.websocket.manager import websocket_manager
from jose import jwt, JWTError
from app.core.config import SECRET_KEY, ALGORITHM
from app.db.session import Session, get_session
from app.services.auth import get_user_by_username
from app.db.session import engine

ws_router = APIRouter()

@ws_router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    token = websocket.query_params.get("token")
    if not token:
        await websocket.close(code=1008)
        return
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            await websocket.close(code=1008)
            return
    except JWTError:
        await websocket.close(code=1008)
        return
    with Session(engine) as db:
        user = get_user_by_username(db, username)
        if not user:
            await websocket.close(code=1008)
            return
        user_id = user.id

    await websocket_manager.connect(websocket, user_id)

    try:
        while True:
            data = await websocket.receive_json()
            action = data.get("action")
            if action == "join":
                room_id = data.get("room")
                if room_id:
                    await websocket_manager.join_room(room_id, user_id)
                    await websocket.send_json({"status": "joined", "room": room_id})
            elif action == "leave":
                room_id = data.get("room")
                if room_id:
                    await websocket_manager.leave_room(room_id, user_id)
                    await websocket.send_json({"status": "left", "room": room_id})
            elif action == "message":
                # persist and broadcast
                room_id = data.get("room")
                content = data.get("content")
                if room_id and content:
                    from app.models.models import ChatMessage
                    from sqlmodel import Session
                    with Session(engine) as db:
                        msg = ChatMessage(room_id=room_id, sender_id=user_id, content=content)
                        db.add(msg)
                        db.commit()
                        db.refresh(msg)
                    await websocket_manager.broadcast_room(room_id, {
                        "type": "chat_message", "room": room_id, "sender": user_id,
                        "content": content, "timestamp": msg.timestamp.isoformat()
                    })
    except WebSocketDisconnect:
        await websocket_manager.disconnect(websocket, user_id)
