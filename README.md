
---

# 📚 Library Management System (FastAPI + WebSockets + JWT + PostgreSQL)

A full-stack ready **FastAPI backend** with modular architecture, authentication, role-based access control, real-time notifications, and complete CRUD for books, users, roles, and borrowing/returning operations.

This backend is production-ready, async, and follows clean architecture with separation of concerns.

---

## 🚀 Features

### ✅ **Authentication & Authorization**

* JWT-based authentication (access & refresh tokens)
* Role-based access control (Admin, Librarian, Member)
* Secure password hashing (passlib + bcrypt)
* Token blacklist for logout

### 📘 **Book Management**

* Add / Update / Delete books
* Borrow & return books
* Track overdue books
* User-specific borrow history
* Return history endpoint

### 👤 **User & Role Management**

* Create users with roles
* Edit user profile
* Role assignment and management

### 🔔 **Real-time Notifications (WebSockets)**

* Notify users when:

  * A book is borrowed
  * A book is returned
  * Return deadline is near
* Each user gets a dedicated WebSocket channel

### 🗂️ Best-practice Project Structure

```
app/
  ├── api/
  │     ├── auth.py
  │     ├── books.py
  │     ├── notifications.py
  │     ├── roles.py
  │     └── users.py
  ├── core/
  │     ├── config.py
  │     ├── security.py
  │     └── jwt.py
  ├── db/
  │     ├── database.py
  │     ├── models.py
  │     └── migrations/
  ├── schemas/
  ├── services/
  │     ├── auth.py
  │     ├── books.py
  │     ├── notifications.py
  │     ├── users.py
  │     └── roles.py
  ├── websocket/
  │     └── manager.py
  └── main.py
```

---

## 🛠️ Installation

### **1. Clone the repo**

```bash
git clone https://github.com/yourusername/libmanager.git
cd libmanager
```

### **2. Create a virtual environment**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### **3. Install dependencies**

```bash
pip install -r requirements.txt
```

### **4. Environment variables**

Create `.env`:

```
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/librarydb
SECRET_KEY=YOUR_SECRET_KEY
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

---

## 🗃️ Run Database Migrations

Using Alembic:

```bash
alembic upgrade head
```

---

## ▶️ Run the Server

```bash
uvicorn app.main:app --reload
```

API will be available at:

👉 [http://localhost:8000](http://localhost:8000)
👉 [http://localhost:8000/docs](http://localhost:8000/docs)

---

## 🔌 WebSocket Notifications

Connect WebSocket:

```
ws://localhost:8000/ws/notifications/{user_id}
```

You will receive automated messages like:

```json
{
  "event": "BOOK_BORROWED",
  "message": "You borrowed 'Zero to One'",
  "timestamp": "2025-11-30T10:22:10"
}
```

---

## 📚 API Endpoints Overview

### **Auth**

| Method | Endpoint         | Description                   |
| ------ | ---------------- | ----------------------------- |
| POST   | `/auth/register` | Create new user               |
| POST   | `/auth/login`    | Login and get tokens          |
| POST   | `/auth/refresh`  | Refresh access token          |
| POST   | `/auth/logout`   | Logout user & blacklist token |

---

### **Books**

| Method | Endpoint                    | Description                           |
| ------ | --------------------------- | ------------------------------------- |
| GET    | `/books/`                   | List all books                        |
| POST   | `/books/`                   | Add book (Admin/Librarian)            |
| PUT    | `/books/{id}`               | Update book                           |
| DELETE | `/books/{id}`               | Delete book                           |
| POST   | `/books/{id}/borrow`        | Borrow book                           |
| POST   | `/books/{id}/return`        | Return borrowed book                  |
| GET    | `/books/returned/{user_id}` | **See all returned books for a user** |

---

### **Users**

| Method | Endpoint      | Description    |
| ------ | ------------- | -------------- |
| GET    | `/users/me`   | Logged-in user |
| GET    | `/users/`     | List all users |
| PUT    | `/users/{id}` | Update user    |

---

### **Roles**

| Method | Endpoint                       | Description         |
| ------ | ------------------------------ | ------------------- |
| GET    | `/roles/`                      | List roles          |
| POST   | `/roles/`                      | Create role         |
| POST   | `/roles/{id}/assign/{user_id}` | Assign role to user |

---

### **Notifications**

| Method    | Endpoint                      | Description                     |
| --------- | ----------------------------- | ------------------------------- |
| GET       | `/notifications/`             | List all notifications for user |
| WebSocket | `/ws/notifications/{user_id}` | Real-time push notifications    |

---

## 🧪 Testing (pytest)

Run all tests:

```bash
pytest
```

---

## 🧱 Tech Stack

### Backend

* FastAPI (async)
* PostgreSQL + asyncpg
* SQLAlchemy ORM
* Pydantic v2
* Alembic
* Python-Jose JWT
* Passlib + bcrypt

### Real-time Layer

* WebSockets
* Custom WebSocket manager

---

## 🤝 Contributing

Pull requests are welcome!
Follow commit message format:

```
feat: add user return history endpoint
fix: jwt import error in auth service
```

---

## 📄 License

MIT License

---

