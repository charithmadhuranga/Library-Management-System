# main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Routers
from app.routers import auth, users, roles, books, websocket

# Database
from app.db.session import init_db

# WebSocket manager (global)
from app.websocket.manager import websocket_manager

app = FastAPI(
    title="Library Management System - FastAPI",
    description="Modular FastAPI Library System with JWT, RBAC, WebSockets, Notifications",
    version="1.0.0",
)

# -----------------------
# CORS (if frontend is separate)
# -----------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # change to frontend URLs in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------
# Include Routers
# -----------------------
app.include_router(auth.auth_router)
app.include_router(users.user_router)
app.include_router(roles.role_router)
app.include_router(books.library_router)
app.include_router(websocket.ws_router)

# -----------------------
# Database initialization
# -----------------------
@app.on_event("startup")
def on_startup():
    init_db()
    print("Database and tables created/verified.")

# -----------------------
# Healthcheck endpoint
# -----------------------
@app.get("/health")
def health():
    return {"status": "ok", "websockets_active_users": len(websocket_manager.active_connections)}

# -----------------------
# Bootstrap admin endpoint
# -----------------------
from fastapi import Query
from app.services.auth import hash_password
from sqlmodel import Session, select
from app.models.models import User, Role
from app.db.session import get_session

@app.post("/bootstrap/init-admin")
def bootstrap_admin(username: str, password: str):
    # get actual session instance
    with next(get_session()) as db:
        if db.exec(select(User).where(User.username == username)).first():
            return {"msg": "Admin user already exists"}

        admin_role = db.exec(select(Role).where(Role.name == "admin")).first()
        if not admin_role:
            admin_role = Role(name="admin", description="Administrator")
            db.add(admin_role)
            db.commit()
            db.refresh(admin_role)

        user = User(
            username=username,
            full_name="Administrator",
            hashed_password=hash_password(password),
            role_id=admin_role.id
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return {"msg": "Admin user created", "username": username}