from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import Session, select
from app.services.auth import authenticate_user, get_current_user
from app.db.session import get_session
from app.core.security import create_access_token, create_refresh_token
from app.models.models import User
from app.models.models import User as UserModel
from app.services.auth import get_user_by_username
from app.models.models import Role
from app.core.security import hash_password

from typing import Optional, Dict, Any

auth_router = APIRouter(prefix="/auth", tags=["auth"])


@auth_router.post("/register", response_model=Dict[str, Any])
def register(user_in: UserModel, db: Session = Depends(get_session)):
    existing = get_user_by_username(db, user_in.username)
    if existing:
        raise HTTPException(status_code=400, detail="Username already registered")

    role = None
    if hasattr(user_in, "role") and user_in.role:
        role = db.exec(select(Role).where(Role.name == user_in.role)).first()
    if not role:
        role = db.exec(select(Role).where(Role.name == "member")).first()
    if not role:
        role = Role(name="member", description="Default member")
        db.add(role)
        db.commit()
        db.refresh(role)

    user = User(username=user_in.username, full_name=user_in.full_name,
                email=user_in.email,
                hashed_password=hash_password(user_in.hashed_password),
                role_id=role.id)
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"msg": "user created", "username": user.username}


@auth_router.post("/token")
def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_session)):
    user = authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail="Incorrect username or password",
                            headers={"WWW-Authenticate": "Bearer"})
    access_token = create_access_token(data={"sub": user.username})
    refresh_token = create_refresh_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer", "refresh_token": refresh_token}


@auth_router.post("/refresh")
def refresh_token(refresh_token: str, db: Session = Depends(get_session)):
    from jose import jwt, JWTError
    from app.core.config import SECRET_KEY, ALGORITHM
    try:
        payload = jwt.decode(refresh_token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Invalid refresh token")
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid refresh token")
    user = get_user_by_username(db, username)
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    access_token = create_access_token(data={"sub": user.username})
    new_refresh = create_refresh_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer", "refresh_token": new_refresh}
