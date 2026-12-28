# Book Recommendation API

A clean, production-style **FastAPI** backend that lets readers register, rate books, and receive personalized recommendations.

Built by **Mahdieh** — Python backend developer working with Django, FastAPI, SQL, and machine learning.

> This project turns my earlier book-recommender experiments (item-based and user-based collaborative filtering, SVD, evaluation) into a usable API with authentication, a database, tests, and Docker support.

## Features

- JWT authentication with hashed passwords
- Register, login, and current-user endpoints
- Book catalog with search, genre filtering, and pagination
- Authenticated book creation
- Create or update a 1–5 star rating
- Personal rating history
- Popular books ranked with a Bayesian average
- Personalized hybrid recommendations with human-readable reasons
- SQLite for instant local development
- PostgreSQL-ready through `DATABASE_URL`
- Docker and Docker Compose setup
- Automated tests with pytest

## Tech Stack

- Python 3.11+
- FastAPI
- SQLAlchemy 2
- Pydantic v2
- PyJWT
- SQLite / PostgreSQL
- Docker
- pytest

## Architecture

```text
app/
  main.py                  FastAPI app and router registration
  config.py                Environment-based settings
  database.py              SQLAlchemy engine and sessions
  models.py                User, Book, Rating models
  schemas.py               Pydantic request/response schemas
  security.py              Password hashing and JWT helpers
  deps.py                  Current-user dependency
  seed.py                  Sample book catalog
  routers/
    auth.py                Register, login, me
    books.py               Catalog, search, popular, create
    ratings.py             Rate books, my ratings
    recommendations.py     Personalized recommendations
  services/
    books.py               Book serialization and popularity scoring
    recommendations.py     Hybrid recommendation engine
tests/
  test_auth.py
  test_books.py
  test_recommendations.py
```

## Recommendation Algorithm

The recommender is intentionally explainable and interview-friendly. For every book the user has not rated, it combines four signals:

1. **Popularity** — a Bayesian average pulls books with very few ratings toward a neutral prior, so one 5-star rating does not outrank a consistently loved book.
2. **Genre affinity** — genres the user rated above neutral receive a boost; disliked genres are pushed down.
3. **Author affinity** — authors the user rated highly receive a stronger boost.
4. **Item-based collaborative filtering** — cosine similarity between books over users who rated both books, weighted by how much the current user liked the similar book.

Each recommendation includes a score and reasons such as “You enjoyed Fantasy books” or “Readers with similar taste liked it.” New users with no ratings receive popular starting points.

## Quick Start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
```

Open the interactive API docs:

```text
http://127.0.0.1:8000/docs
```

The API creates its tables and seeds a sample catalog on first startup.

## Docker

Run the API with PostgreSQL:

```bash
docker compose up --build
```

Then open:

```text
http://127.0.0.1:8000/docs
```

## Configuration

Copy `.env.example` values into your environment as needed:

```bash
DATABASE_URL=sqlite:///./books.db
SECRET_KEY=change-me-in-production
ACCESS_TOKEN_EXPIRE_MINUTES=1440
```

PostgreSQL example:

```bash
DATABASE_URL=postgresql://books:books@localhost:5432/books
```

## API Examples

Register:

```bash
curl -X POST http://127.0.0.1:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"reader@example.com","password":"strong-password","full_name":"Reader"}'
```

Login:

```bash
curl -X POST http://127.0.0.1:8000/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=reader@example.com&password=strong-password"
```

Search books:

```bash
curl "http://127.0.0.1:8000/books?q=dune"
```

Rate a book:

```bash
curl -X POST http://127.0.0.1:8000/books/3/ratings \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"score":5}'
```

Get recommendations:

```bash
curl http://127.0.0.1:8000/users/me/recommendations \
  -H "Authorization: Bearer <token>"
```

## Main Endpoints

| Method | Endpoint | Auth | Description |
|---|---|---:|---|
| GET | `/health` | No | Health check |
| POST | `/auth/register` | No | Create account |
| POST | `/auth/login` | No | Get JWT access token |
| GET | `/auth/me` | Yes | Current user |
| GET | `/books` | No | List/search/filter books |
| GET | `/books/popular` | No | Popular books |
| GET | `/books/{id}` | No | Book details |
| POST | `/books` | Yes | Create a book |
| POST | `/books/{id}/ratings` | Yes | Create/update rating |
| GET | `/users/me/ratings` | Yes | My ratings |
| GET | `/users/me/recommendations` | Yes | Personalized recommendations |

## Testing

```bash
pytest -q
```

Tests cover authentication, duplicate registration, book search/filtering, book creation, rating validation and updates, popular books, and recommendation behavior.

## Roadmap

- Alembic migrations
- Redis caching for popular books and recommendations
- Refresh tokens and password reset
- Admin roles and moderation
- Import a larger public book dataset
- Matrix-factorization model trained offline
- CI with GitHub Actions
- Deployment guide

## Author

**Mahdieh**  
Python Backend Developer — Django, FastAPI, SQL, Machine Learning  
GitHub: https://github.com/mahdieh-gholinia
