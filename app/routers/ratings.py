from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models import Book, Rating, User
from app.schemas import MyRatingOut, RatingCreate, RatingOut
from app.services.books import book_to_out

router = APIRouter(tags=["ratings"])


@router.post(
    "/books/{book_id}/ratings",
    response_model=RatingOut,
    status_code=status.HTTP_201_CREATED,
)
def rate_book(
    book_id: int,
    payload: RatingCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Rating:
    book = db.get(Book, book_id)
    if book is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")

    rating = (
        db.query(Rating)
        .filter(Rating.user_id == current_user.id, Rating.book_id == book_id)
        .first()
    )
    if rating is None:
        rating = Rating(user_id=current_user.id, book_id=book_id, score=payload.score)
        db.add(rating)
    else:
        rating.score = payload.score

    db.commit()
    db.refresh(rating)
    return rating


@router.get("/users/me/ratings", response_model=list[MyRatingOut])
def my_ratings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[MyRatingOut]:
    ratings = (
        db.query(Rating)
        .filter(Rating.user_id == current_user.id)
        .order_by(Rating.updated_at.desc())
        .all()
    )
    return [
        MyRatingOut(
            id=rating.id,
            book_id=rating.book_id,
            score=rating.score,
            created_at=rating.created_at,
            updated_at=rating.updated_at,
            book=book_to_out(db, rating.book),
        )
        for rating in ratings
    ]
