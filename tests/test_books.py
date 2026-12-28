def test_list_search_and_filter_books(client):
    response = client.get("/books")
    assert response.status_code == 200
    assert len(response.json()) >= 10

    search = client.get("/books", params={"q": "Dune"})
    assert search.status_code == 200
    assert [book["title"] for book in search.json()] == ["Dune"]

    genre = client.get("/books", params={"genre": "Fantasy"})
    assert genre.status_code == 200
    assert genre.json()
    assert all(book["genre"] == "Fantasy" for book in genre.json())


def test_create_book_requires_auth(client):
    payload = {"title": "New Book", "author": "New Author", "genre": "Fantasy"}
    assert client.post("/books", json=payload).status_code == 401


def test_create_and_get_book(client, auth_headers):
    payload = {
        "title": "The Left Hand of Darkness",
        "author": "Ursula K. Le Guin",
        "genre": "Science Fiction",
        "publication_year": 1969,
        "isbn": "9780441478125",
    }
    created = client.post("/books", json=payload, headers=auth_headers)
    assert created.status_code == 201
    book_id = created.json()["id"]

    fetched = client.get(f"/books/{book_id}")
    assert fetched.status_code == 200
    assert fetched.json()["title"] == payload["title"]

    duplicate = client.post("/books", json=payload, headers=auth_headers)
    assert duplicate.status_code == 409


def test_popular_books(client, auth_headers):
    books = client.get("/books", params={"limit": 3}).json()
    for book in books:
        response = client.post(
            f"/books/{book['id']}/ratings",
            json={"score": 5},
            headers=auth_headers,
        )
        assert response.status_code == 201

    popular = client.get("/books/popular", params={"limit": 3})
    assert popular.status_code == 200
    assert len(popular.json()) == 3
    assert popular.json()[0]["ratings_count"] >= 1
