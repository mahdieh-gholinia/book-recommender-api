from sqlalchemy.orm import Session

from app.models import Book

SAMPLE_BOOKS = [
    ("The Name of the Wind", "Patrick Rothfuss", "Fantasy", "A gifted young man grows into a legendary wizard.", 2007),
    ("The Hobbit", "J.R.R. Tolkien", "Fantasy", "Bilbo Baggins joins dwarves on a quest for treasure.", 1937),
    ("Dune", "Frank Herbert", "Science Fiction", "Paul Atreides travels to the desert planet Arrakis.", 1965),
    ("Foundation", "Isaac Asimov", "Science Fiction", "A mathematician predicts the fall of a galactic empire.", 1951),
    ("Pride and Prejudice", "Jane Austen", "Romance", "Elizabeth Bennet navigates love, class, and misunderstanding.", 1813),
    ("Jane Eyre", "Charlotte Bronte", "Romance", "An orphaned governess finds independence and love.", 1847),
    ("The Silent Patient", "Alex Michaelides", "Thriller", "A psychotherapist investigates a patient who stopped speaking.", 2019),
    ("Gone Girl", "Gillian Flynn", "Thriller", "A marriage becomes the center of a disappearance mystery.", 2012),
    ("Sapiens", "Yuval Noah Harari", "History", "A sweeping history of humankind.", 2011),
    ("The Guns of August", "Barbara Tuchman", "History", "The opening month of the First World War.", 1962),
    ("Atomic Habits", "James Clear", "Self Development", "Small habits, remarkable results.", 2018),
    ("Deep Work", "Cal Newport", "Self Development", "Rules for focused success in a distracted world.", 2016),
    ("The Midnight Library", "Matt Haig", "Fantasy", "Between life and death there is a library of possible lives.", 2020),
    ("Project Hail Mary", "Andy Weir", "Science Fiction", "A lone astronaut wakes up with no memory on a desperate mission.", 2021),
    ("Educated", "Tara Westover", "Memoir", "A memoir about education, family, and self-invention.", 2018),
    ("Becoming", "Michelle Obama", "Memoir", "The memoir of the former First Lady of the United States.", 2018),
]


def seed_books(db: Session) -> None:
    if db.query(Book).count() > 0:
        return
    db.add_all(
        Book(
            title=title,
            author=author,
            genre=genre,
            description=description,
            publication_year=year,
        )
        for title, author, genre, description, year in SAMPLE_BOOKS
    )
    db.commit()
