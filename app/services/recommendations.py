import math
from collections import defaultdict

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models import Book, Rating, User
from app.schemas import RecommendationOut
from app.services.books import book_to_out, popularity_score


def _item_similarity(
    candidate_id: int,
    rated_book_id: int,
    ratings_by_book: dict[int, dict[int, float]],
) -> float:
    """Cosine similarity between two books over users who rated both."""
    candidate_ratings = ratings_by_book.get(candidate_id, {})
    rated_ratings = ratings_by_book.get(rated_book_id, {})
    common_users = set(candidate_ratings) & set(rated_ratings)
    if not common_users:
        return 0.0

    numerator = sum(
        (candidate_ratings[user_id] - 3.0) * (rated_ratings[user_id] - 3.0)
        for user_id in common_users
    )
    candidate_norm = math.sqrt(
        sum((candidate_ratings[user_id] - 3.0) ** 2 for user_id in common_users)
    )
    rated_norm = math.sqrt(
        sum((rated_ratings[user_id] - 3.0) ** 2 for user_id in common_users)
    )
    if candidate_norm == 0 or rated_norm == 0:
        return 0.0
    return numerator / (candidate_norm * rated_norm)


def recommend_books(db: Session, user: User, limit: int = 10) -> list[RecommendationOut]:
    books = db.query(Book).all()
    if not books:
        return []

    all_ratings = db.query(Rating).all()
    user_ratings = [rating for rating in all_ratings if rating.user_id == user.id]
    rated_book_ids = {rating.book_id for rating in user_ratings}
    books_by_id = {book.id: book for book in books}

    stats = {
        book_id: (average, count)
        for book_id, average, count in db.query(
            Rating.book_id, func.avg(Rating.score), func.count(Rating.id)
        )
        .group_by(Rating.book_id)
        .all()
    }

    # Content affinity: genres/authors the user rated above the neutral point.
    genre_affinity: dict[str, float] = defaultdict(float)
    author_affinity: dict[str, float] = defaultdict(float)
    for rating in user_ratings:
        book = books_by_id.get(rating.book_id)
        if book is None:
            continue
        weight = rating.score - 3.0
        genre_affinity[book.genre] += weight
        author_affinity[book.author] += weight

    ratings_by_book: dict[int, dict[int, float]] = defaultdict(dict)
    for rating in all_ratings:
        ratings_by_book[rating.book_id][rating.user_id] = rating.score

    recommendations: list[RecommendationOut] = []
    for book in books:
        if book.id in rated_book_ids:
            continue

        average, count = stats.get(book.id, (None, 0))
        score = popularity_score(
            float(average) if average is not None else None, int(count or 0)
        )
        reasons: list[str] = []

        if count:
            reasons.append("Popular with other readers")

        genre_weight = genre_affinity.get(book.genre, 0.0)
        if genre_weight:
            score += 0.35 * genre_weight
            if genre_weight > 0:
                reasons.append(f"You enjoyed {book.genre} books")

        author_weight = author_affinity.get(book.author, 0.0)
        if author_weight:
            score += 0.5 * author_weight
            if author_weight > 0:
                reasons.append(f"You rated {book.author} highly")

        similarity_total = 0.0
        for rating in user_ratings:
            similarity = _item_similarity(book.id, rating.book_id, ratings_by_book)
            similarity_total += similarity * (rating.score - 3.0)
        if similarity_total:
            score += 0.6 * similarity_total
            if similarity_total > 0:
                reasons.append("Readers with similar taste liked it")

        if not user_ratings:
            reasons = ["Popular starting point for new readers"]

        recommendations.append(
            RecommendationOut(
                book=book_to_out(db, book),
                score=round(score, 3),
                reasons=reasons or ["Matches your reading profile"],
            )
        )

    recommendations.sort(key=lambda item: item.score, reverse=True)
    return recommendations[:limit]
