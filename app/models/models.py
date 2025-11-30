from typing import Optional, List

from pydantic import BaseModel
from sqlmodel import Field, SQLModel, Relationship
from datetime import datetime
import uuid

class RoleBase(SQLModel):
    name: str
    description: Optional[str] = None

class Role(RoleBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    users: List["User"] = Relationship(back_populates="role")

class UserBase(SQLModel):
    username: str
    full_name: Optional[str] = None
    email: Optional[str] = None

class User(UserBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    hashed_password: str
    role_id: Optional[int] = Field(default=None, foreign_key="role.id")
    role: Optional[Role] = Relationship(back_populates="users")
    notifications: List["Notification"] = Relationship(back_populates="user")

class AuthorBase(SQLModel):
    name: str
    bio: Optional[str] = None

class Author(AuthorBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    books: List["Book"] = Relationship(back_populates="author")

class BookBase(SQLModel):
    title: str
    isbn: Optional[str] = None
    description: Optional[str] = None
    copies_total: int = 1
    copies_available: int = 1

class Book(BookBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    author_id: Optional[int] = Field(default=None, foreign_key="author.id")
    author: Optional[Author] = Relationship(back_populates="books")

class BorrowRecord(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    book_id: int = Field(foreign_key="book.id")
    borrowed_at: datetime = Field(default_factory=datetime.utcnow)
    returned_at: Optional[datetime] = None

class ChatRoom(SQLModel, table=True):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    name: Optional[str] = None
    is_group: bool = False

class ChatMessage(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    room_id: str = Field(foreign_key="chatroom.id")
    sender_id: int = Field(foreign_key="user.id")
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class Notification(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    title: str
    message: str
    is_read: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)
    user: Optional[User] = Relationship(back_populates="notifications")

class BorrowRecordRead(BaseModel):
    id: int
    user_id: int
    book_id: int
    borrowed_at: datetime
    returned_at: datetime | None = None

    class Config:
        from_attributes = True