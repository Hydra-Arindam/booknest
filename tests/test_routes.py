import pytest

from app import create_app
from app.extensions import db
from app.seed import seed_database


class AppTestConfig:
    TESTING = True
    SECRET_KEY = "test-only-secret"
    WTF_CSRF_ENABLED = False
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"


@pytest.fixture()
def client():
    app = create_app(AppTestConfig)
    with app.app_context():
        db.create_all()
        seed_database()
        with app.test_client() as test_client:
            yield test_client
        db.session.remove()
        db.drop_all()


def test_home_and_catalog_render_seeded_books(client):
    res = client.get("/")
    assert res.status_code == 200
    assert b"The Art of Quiet Thinking" in res.data

    browse = client.get("/books?q=Resilient")
    assert browse.status_code == 200
    assert b"Designing Resilient Systems" in browse.data
    assert b"Harbor of Glass Lanterns" not in browse.data


def test_api_books_and_404_json(client):
    api_res = client.get("/api/books?category=science-tech")
    assert api_res.status_code == 200
    books = api_res.get_json()["books"]
    assert len(books) >= 2

    missing = client.get("/does-not-exist", headers={"Accept": "application/json"})
    assert missing.status_code == 404
    assert missing.get_json()["error"] == "Not found"


def test_register_login_and_library_workflow(client):
    reg = client.post(
        "/register",
        data={
            "full_name": "Priya Nair",
            "email": "priya@example.com",
            "password": "Password123!",
        },
        follow_redirects=True,
    )
    assert reg.status_code == 200
    assert b"Welcome to BOOKNEST" in reg.data

    # Save reading progress to completion and verify dashboard
    progress = client.post(
        "/books/1/progress",
        data={"current_page": "4", "completed": "1"},
        follow_redirects=True,
    )
    assert progress.status_code == 200
    assert b"Saved progress: page 4 of 4" in progress.data

    # Add a bookmark
    bookmark = client.post(
        "/books/1/bookmarks",
        data={"page_number": "2", "note": "Great margin note tip"},
        follow_redirects=True,
    )
    assert bookmark.status_code == 200
    assert b"Great margin note tip" in bookmark.data

    # Create a reading list and add a book
    lst = client.post(
        "/lists",
        data={"name": "Top Picks", "description": "Weekend reads"},
        follow_redirects=True,
    )
    assert lst.status_code == 200
    assert b"Top Picks" in lst.data

    # Post a review
    rev = client.post(
        "/books/1/reviews",
        data={"rating": "5", "title": "Inspiring", "body": "Loved every chapter."},
        follow_redirects=True,
    )
    assert rev.status_code == 200
    assert b"Inspiring" in rev.data
