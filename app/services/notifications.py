import asyncio
from app.models.models import Notification
from app.db.session import Session, get_session
from app.websocket.manager import websocket_manager

def create_notification(db, user_id: int, title: str, message: str):
    notif = Notification(user_id=user_id, title=title, message=message)
    db.add(notif)
    db.commit()
    db.refresh(notif)

    async def push():
        await websocket_manager.push_notification_to_user(user_id, notif.dict())

    try:
        # If we are inside an async endpoint
        loop = asyncio.get_running_loop()
        loop.create_task(push())
    except RuntimeError:
        # We are inside AnyIO worker thread → no event loop
        # Get the *main* event loop from the event loop policy
        try:
            loop = asyncio.get_event_loop_policy().get_event_loop()
            loop.call_soon_threadsafe(asyncio.create_task, push())
        except Exception:
            # SAFEST fallback: start a new temporary loop (always works)
            thread_loop = asyncio.new_event_loop()
            thread_loop.run_until_complete(push())
            thread_loop.close()

    return notif