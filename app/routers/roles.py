from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from app.models.models import Role, User
from app.db.session import get_session
from app.services.auth import require_role

role_router = APIRouter(prefix="/roles", tags=["roles"], dependencies=[Depends(require_role("admin"))])

@role_router.post("/")
def create_role(role: Role, db: Session = Depends(get_session)):
    db.add(role)
    db.commit()
    db.refresh(role)
    return role

@role_router.get("/")
def list_roles(db: Session = Depends(get_session)):
    return db.exec(select(Role)).all()

@role_router.post("/assign")
def assign_role(username: str, role_name: str, db: Session = Depends(get_session)):
    user = db.exec(select(User).where(User.username == username)).first()
    role = db.exec(select(Role).where(Role.name == role_name)).first()
    if not user or not role:
        raise HTTPException(status_code=404, detail="Not found")
    user.role_id = role.id
    db.add(user)
    db.commit()
    return {"msg": "assigned"}
