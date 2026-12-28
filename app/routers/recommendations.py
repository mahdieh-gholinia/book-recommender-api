from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models import User
from app.schemas import RecommendationOut
from app.services.recommendations import recommend_books

router = APIRouter(tags=["recommendations"])


@router.get("/users/me/recommendations", response_model=list[RecommendationOut])
def my_recommendations(
    limit: int = Query(default=10, ge=1, le=50),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[RecommendationOut]:
    return recommend_books(db, current_user, limit=limit)
