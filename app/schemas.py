from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    full_name: str | None = Field(default=None, max_length=120)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    full_name: str | None
    created_at: datetime


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class BookCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    author: str = Field(min_length=1, max_length=180)
    genre: str = Field(min_length=1, max_length=100)
    description: str | None = None
    isbn: str | None = Field(default=None, max_length=32)
    publication_year: int | None = Field(default=None, ge=0, le=2100)


class BookOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    author: str
    genre: str
    description: str | None
    isbn: str | None
    publication_year: int | None
    average_rating: float | None = None
    ratings_count: int = 0


class RatingCreate(BaseModel):
    score: float = Field(ge=1, le=5)


class RatingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    book_id: int
    score: float
    created_at: datetime
    updated_at: datetime


class MyRatingOut(RatingOut):
    book: BookOut


class RecommendationOut(BaseModel):
    book: BookOut
    score: float
    reasons: list[str]
