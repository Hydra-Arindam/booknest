"""Initial database seeding for BOOKNEST."""

from datetime import datetime, timezone

from werkzeug.security import generate_password_hash

from .extensions import db
from .models import (
    Author,
    Book,
    Category,
    ReadingChallenge,
    ReadingList,
    ReadingProgress,
    Recommendation,
    Review,
    User,
    UserChallenge,
)


def seed_database():
    """Populate initial catalog, users, reviews, and challenges if empty."""
    if db.session.query(Book.id).first() is not None:
        return

    now = datetime.now(timezone.utc).replace(tzinfo=None)

    reader = User(
        full_name="Aarav Sen",
        email="reader@booknest.local",
        password_hash=generate_password_hash("Booknest123!"),
        role="reader",
        bio="Evening reader exploring science, essays, and timeless fiction.",
    )
    curator = User(
        full_name="Maya Lin",
        email="curator@booknest.local",
        password_hash=generate_password_hash("BooknestAdmin123!"),
        role="admin",
        bio="BOOKNEST library curator and community host.",
    )
    db.session.add_all([reader, curator])
    db.session.flush()

    categories = {
        "fiction": Category(name="Fiction", slug="fiction", description="Literary novels, short stories, and contemporary narratives."),
        "science-tech": Category(name="Science & Tech", slug="science-tech", description="Computing, physics, systems thinking, and discovery."),
        "philosophy": Category(name="Philosophy", slug="philosophy", description="Ideas on ethics, clarity, craft, and human thought."),
        "history": Category(name="History", slug="history", description="Civilizations, biographies, and turning points."),
        "self-growth": Category(name="Self-Growth", slug="self-growth", description="Habits, creativity, and lifelong learning."),
        "classics": Category(name="Classics", slug="classics", description="Enduring works across generations."),
    }
    db.session.add_all(categories.values())

    authors = {
        "elena": Author(name="Elena Vance", biography="Essayist and researcher focused on attention and deep reading."),
        "marcus": Author(name="Marcus Thorne", biography="Distributed systems architect and technical author."),
        "clara": Author(name="Clara Sato", biography="Novelist exploring coastal communities and memory."),
        "julian": Author(name="Julian Mercer", biography="Historian of science and Enlightenment workshops."),
        "nadia": Author(name="Nadia Okafor", biography="Cognitive psychologist and educator."),
        "leo": Author(name="Leo K. Verma", biography="Author of field guides on craft and creative practice."),
    }
    db.session.add_all(authors.values())
    db.session.flush()

    books_spec = [
        {
            "title": "The Art of Quiet Thinking",
            "subtitle": "Reclaiming Attention in an Age of Noise",
            "description": "A practical guide to slow reading, margin notes, and building a daily ritual for deep comprehension.",
            "isbn": "978-1-900101-01-1",
            "page_count": 4,
            "language": "English",
            "publication_year": 2025,
            "authors": [authors["elena"]],
            "categories": [categories["philosophy"], categories["self-growth"]],
        },
        {
            "title": "Designing Resilient Systems",
            "subtitle": "Patterns for Software That Endures",
            "description": "From failure domains to clean abstractions, learn how thoughtful architecture keeps complex software calm under pressure.",
            "isbn": "978-1-900101-02-8",
            "page_count": 5,
            "language": "English",
            "publication_year": 2024,
            "authors": [authors["marcus"]],
            "categories": [categories["science-tech"]],
        },
        {
            "title": "Harbor of Glass Lanterns",
            "subtitle": "A Novel of Letters and Tides",
            "description": "When an archivist inherits a lighthouse library on a northern island, hidden correspondence reshapes three generations.",
            "isbn": "978-1-900101-03-5",
            "page_count": 5,
            "language": "English",
            "publication_year": 2025,
            "authors": [authors["clara"]],
            "categories": [categories["fiction"], categories["classics"]],
        },
        {
            "title": "Clockwork & Compass",
            "subtitle": "How Craftsmen Built the Modern World",
            "description": "Stories of brassmakers, navigators, and early astronomers whose precision instruments transformed human exploration.",
            "isbn": "978-1-900101-04-2",
            "page_count": 4,
            "language": "English",
            "publication_year": 2023,
            "authors": [authors["julian"]],
            "categories": [categories["history"], categories["science-tech"]],
        },
        {
            "title": "Memory Gardens",
            "subtitle": "How Stories Shape What We Keep",
            "description": "Drawing on cognitive science and oral traditions, Nadia Okafor shows why narrative beats rote repetition.",
            "isbn": "978-1-900101-05-9",
            "page_count": 4,
            "language": "English",
            "publication_year": 2024,
            "authors": [authors["nadia"]],
            "categories": [categories["science-tech"], categories["self-growth"]],
        },
        {
            "title": "The Apprentice's Notebook",
            "subtitle": "Small Habits for Lifelong Makers",
            "description": "Short, luminous reflections on deliberate practice, creative patience, and finishing work you are proud of.",
            "isbn": "978-1-900101-06-6",
            "page_count": 4,
            "language": "English",
            "publication_year": 2026,
            "authors": [authors["leo"]],
            "categories": [categories["self-growth"], categories["philosophy"]],
        },
        {
            "title": "Letters from the Observatory",
            "subtitle": "Essays on Curiosity & Wonder",
            "description": "A collection of midnight dispatches written between eclipse expeditions and quiet mornings in rural observatories.",
            "isbn": "978-1-900101-07-3",
            "page_count": 4,
            "language": "English",
            "publication_year": 2022,
            "authors": [authors["julian"], authors["elena"]],
            "categories": [categories["classics"], categories["science-tech"]],
        },
        {
            "title": "Footpaths Across the Valley",
            "subtitle": "Tales of Village Libraries",
            "description": "Heartwarming interconnected stories about readers, bookbinders, and traveling libraries across mountain towns.",
            "isbn": "978-1-900101-08-0",
            "page_count": 5,
            "language": "English",
            "publication_year": 2025,
            "authors": [authors["clara"]],
            "categories": [categories["fiction"]],
        },
    ]

    created_books = []
    for item in books_spec:
        book = Book(
            title=item["title"],
            subtitle=item["subtitle"],
            description=item["description"],
            isbn=item["isbn"],
            page_count=item["page_count"],
            language=item["language"],
            publication_year=item["publication_year"],
            status="published",
            published_at=now,
            authors=item["authors"],
            categories=item["categories"],
        )
        db.session.add(book)
        created_books.append(book)
    db.session.flush()

    default_list = ReadingList(
        user_id=reader.id,
        name="Want to Read",
        description="Books queued up for upcoming evenings.",
        is_public=True,
    )
    favorites_list = ReadingList(
        user_id=reader.id,
        name="Weekend Favorites",
        description="Memorable reads worth revisiting.",
        is_public=True,
    )
    default_list.books.extend([created_books[1], created_books[2]])
    favorites_list.books.extend([created_books[0]])
    db.session.add_all([default_list, favorites_list])

    db.session.add_all([
        ReadingProgress(
            user_id=reader.id,
            book_id=created_books[0].id,
            current_page=2,
            progress_percent=50,
            completed=False,
        ),
        Review(
            user_id=curator.id,
            book_id=created_books[0].id,
            rating=5,
            title="A calm reset for busy readers",
            body="Short chapters packed with thoughtful advice on building a sustainable reading habit.",
        ),
        Review(
            user_id=reader.id,
            book_id=created_books[1].id,
            rating=5,
            title="Clear and deeply practical",
            body="Explains complex engineering trade-offs with rare clarity and memorable real-world analogies.",
        ),
        Review(
            user_id=curator.id,
            book_id=created_books[2].id,
            rating=4,
            title="Atmospheric and evocative",
            body="The coastal setting feels alive on every page.",
        ),
        Recommendation(
            user_id=reader.id,
            book_id=created_books[3].id,
            reason="Because you enjoyed Science & Tech and thoughtful non-fiction.",
            source="system",
        ),
    ])

    challenge = ReadingChallenge(
        title="2026 Reading Odyssey",
        description="Complete 5 books this year and record your favorite passages along the way.",
        target_books=5,
        is_active=True,
    )
    db.session.add(challenge)
    db.session.flush()
    db.session.add(UserChallenge(user_id=reader.id, challenge_id=challenge.id, completed_books=0, is_completed=False))
    db.session.commit()
