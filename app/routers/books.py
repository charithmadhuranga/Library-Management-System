from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from app.services.auth import require_role, get_current_user
from app.db.session import get_session
from app.services.notifications import create_notification
from app.models.models import Author, Book, BorrowRecord, User, BorrowRecordRead
from typing import Optional, List
from datetime import datetime

library_router = APIRouter(prefix="/library", tags=["library"])

@library_router.post("/authors", dependencies=[Depends(require_role("admin","librarian"))])
def create_author(author: Author, db: Session = Depends(get_session)):
    db.add(author)
    db.commit()
    db.refresh(author)
    return author

@library_router.get("/authors", response_model=List[Author])
def list_authors(db: Session = Depends(get_session)):
    return db.exec(select(Author)).all()

@library_router.post("/books", dependencies=[Depends(require_role("admin","librarian"))])
def create_book(book: Book, db: Session = Depends(get_session)):
    db.add(book)
    db.commit()
    db.refresh(book)
    return book

@library_router.get("/books")
def list_books(q: Optional[str] = None, db: Session = Depends(get_session)):
    stmt = select(Book)
    if q:
        stmt = stmt.where(Book.title.contains(q))
    return db.exec(stmt).all()

@library_router.post("/borrow/{book_id}", response_model=BorrowRecordRead)
def borrow_book(book_id: int,
                current_user: User = Depends(get_current_user),
                db: Session = Depends(get_session)):

    book = db.get(Book, book_id)
    if not book or book.copies_available < 1:
        raise HTTPException(status_code=400, detail="Book not available")

    book.copies_available -= 1
    br = BorrowRecord(user_id=current_user.id, book_id=book.id)

    db.add(book)
    db.add(br)
    db.commit()
    db.refresh(br)

    # fire and forget notification
    create_notification(db, current_user.id,
                        f"Borrowed: {book.title}",
                        f"You borrowed '{book.title}'")

    return br

@library_router.get("/my/borrowed", response_model=List[BorrowRecordRead])
def my_borrowed_books(current_user: User = Depends(get_current_user),
                      db: Session = Depends(get_session)):
    query = select(BorrowRecord).where(BorrowRecord.user_id == current_user.id)
    return db.exec(query).all()

@library_router.get("/my/returned", response_model=List[BorrowRecordRead])
def my_returned_books(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_session)
):
    query = (
        select(BorrowRecord)
        .where(BorrowRecord.user_id == current_user.id)
        .where(BorrowRecord.returned_at.is_not(None))
    )
    return db.exec(query).all()


@library_router.post("/return/{borrow_id}", response_model=BorrowRecordRead)
def return_book(borrow_id: int,
                current_user: User = Depends(get_current_user),
                db: Session = Depends(get_session)):

    br = db.get(BorrowRecord, borrow_id)
    if not br or br.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Borrow record not found")

    if br.returned_at:
        raise HTTPException(status_code=400, detail="Already returned")

    br.returned_at = datetime.utcnow()

    book = db.get(Book, br.book_id)
    if book:
        book.copies_available += 1
        db.add(book)

    db.add(br)
    db.commit()
    db.refresh(br)

    create_notification(db, current_user.id,
                        f"Returned: {book.title}",
                        f"You returned '{book.title}'")

    return br
