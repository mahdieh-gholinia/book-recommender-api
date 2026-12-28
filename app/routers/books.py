from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models import Book, Rating, User
from app.schemas import BookCreate, BookOut
from app.services.books import book_to_out, popularity_score

router = APIRouter(prefix="/books", tags=["books"])


@router.get("", response_model=list[BookOut])
def list_books(
    q: str | None = Query(default=None, description="Search title, author, or genre"),
    genre: str | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> list[BookOut]:
    query = db.query(Book)
    if q:
        pattern = f"%{q}%"
        query = query.filter(
            or_(
                Book.title.ilike(pattern),
                Book.author.ilike(pattern),
                Book.genre.ilike(pattern),
            )
        )
    if genre:
        query = query.filter(Book.genre.ilike(genre))

    books = query.order_by(Book.title).offset(offset).limit(limit).all()
    return [book_to_out(db, book) for book in books]


@router.get("/popular", response_model=list[BookOut])
def popular_books(
    limit: int = Query(default=10, ge=1, le=50),
    db: Session = Depends(get_db),
) -> list[BookOut]:
    books = db.query(Book).all()
    stats = {
        book_id: (average, count)
        for book_id, average, count in db.query(
            Rating.book_id, func.avg(Rating.score), func.count(Rating.id)
        )
        .group_by(Rating.book_id)
        .all()
    }

    def sort_key(book: Book) -> tuple[float, int]:
        average, count = stats.get(book.id, (None, 0))
        return (
            popularity_score(
                float(average) if average is not None else None, int(count or 0)
            ),
            int(count or 0),
        )

    ranked = sorted(books, key=sort_key, reverse=True)[:limit]
    return [book_to_out(db, book) for book in ranked]


@router.post("", response_model=BookOut, status_code=status.HTTP_201_CREATED)
def create_book(
    payload: BookCreate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> BookOut:
    if payload.isbn:
        existing = db.query(Book).filter(Book.isbn == payload.isbn).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A book with this ISBN already exists",
            )
    book = Book(**payload.model_dump())
    db.add(book)
    db.commit()
    db.refresh(book)
    return book_to_out(db, book)


@router.get("/{book_id}", response_model=BookOut)
def get_book(book_id: int, db: Session = Depends(get_db)) -> BookOut:
    book = db.get(Book, book_id)
    if book is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")
    return book_to_out(db, book)
