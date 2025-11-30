from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from app.services.auth import get_current_user
from app.services.notifications import create_notification
from app.db.session import get_session
from app.models.models import User, Notification
from typing import List

user_router = APIRouter(prefix="/users", tags=["users"])

@user_router.get("/me")
def read_current_user(current_user: User = Depends(get_current_user)):
    return current_user

@user_router.get("/{user_id}/notifications", response_model=List[Notification])
def list_notifications(user_id: int, current_user: User = Depends(get_current_user),
                       db: Session = Depends(get_session)):
    if current_user.id != user_id and (current_user.role is None or current_user.role.name != "admin"):
        raise HTTPException(status_code=403, detail="Not permitted")
    notifs = db.exec(select(Notification).where(Notification.user_id == user_id).order_by(Notification.created_at.desc())).all()
    return notifs

@user_router.post("/{user_id}/notifications/read")
def mark_notifications_read(user_id: int, notif_ids: List[int],
                            current_user: User = Depends(get_current_user),
                            db: Session = Depends(get_session)):
    if current_user.id != user_id and (current_user.role is None or current_user.role.name != "admin"):
        raise HTTPException(status_code=403, detail="Not permitted")
    for nid in notif_ids:
        n = db.get(Notification, nid)
        if n and n.user_id == user_id:
            n.is_read = True
            db.add(n)
    db.commit()
    return {"msg": "marked"}
