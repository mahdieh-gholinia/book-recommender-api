from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import Base, SessionLocal, engine
from app.routers import auth, books, ratings, recommendations
from app.seed import seed_books


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        seed_books(db)
    yield


app = FastAPI(
    title="Book Recommendation API",
    description=(
        "A FastAPI portfolio project with JWT authentication, book ratings, "
        "and hybrid personalized recommendations."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(auth.router)
app.include_router(books.router)
app.include_router(ratings.router)
app.include_router(recommendations.router)


@app.get("/health", tags=["health"])
def health() -> dict[str, str]:
    return {"status": "ok"}
