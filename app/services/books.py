from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models import Book, Rating
from app.schemas import BookOut


def book_to_out(db: Session, book: Book) -> BookOut:
    average, count = (
        db.query(func.avg(Rating.score), func.count(Rating.id))
        .filter(Rating.book_id == book.id)
        .one()
    )
    return BookOut(
        id=book.id,
        title=book.title,
        author=book.author,
        genre=book.genre,
        description=book.description,
        isbn=book.isbn,
        publication_year=book.publication_year,
        average_rating=round(float(average), 2) if average is not None else None,
        ratings_count=int(count or 0),
    )


def popularity_score(average_rating: float | None, ratings_count: int) -> float:
    """Bayesian average: books with few ratings are pulled toward 3.5."""
    prior_mean = 3.5
    prior_weight = 5
    if average_rating is None or ratings_count == 0:
        return prior_mean
    return (
        average_rating * ratings_count + prior_mean * prior_weight
    ) / (ratings_count + prior_weight)
