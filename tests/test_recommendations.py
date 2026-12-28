def test_rate_book_and_my_ratings(client, auth_headers):
    book = client.get("/books", params={"q": "Dune"}).json()[0]

    rated = client.post(
        f"/books/{book['id']}/ratings",
        json={"score": 5},
        headers=auth_headers,
    )
    assert rated.status_code == 201
    assert rated.json()["score"] == 5

    updated = client.post(
        f"/books/{book['id']}/ratings",
        json={"score": 4},
        headers=auth_headers,
    )
    assert updated.status_code == 201
    assert updated.json()["score"] == 4

    mine = client.get("/users/me/ratings", headers=auth_headers)
    assert mine.status_code == 200
    assert len(mine.json()) == 1
    assert mine.json()[0]["book"]["title"] == "Dune"


def test_rating_validation(client, auth_headers):
    book = client.get("/books", params={"limit": 1}).json()[0]
    response = client.post(
        f"/books/{book['id']}/ratings",
        json={"score": 6},
        headers=auth_headers,
    )
    assert response.status_code == 422


def test_recommendations_exclude_rated_books(client, auth_headers):
    fantasy_books = client.get("/books", params={"genre": "Fantasy"}).json()
    rated_ids = set()
    for book in fantasy_books[:2]:
        rated_ids.add(book["id"])
        response = client.post(
            f"/books/{book['id']}/ratings",
            json={"score": 5},
            headers=auth_headers,
        )
        assert response.status_code == 201

    recommendations = client.get(
        "/users/me/recommendations",
        params={"limit": 5},
        headers=auth_headers,
    )
    assert recommendations.status_code == 200
    assert recommendations.json()
    assert all(item["book"]["id"] not in rated_ids for item in recommendations.json())
    assert all(item["reasons"] for item in recommendations.json())


def test_recommendations_require_auth(client):
    assert client.get("/users/me/recommendations").status_code == 401
