from app import create_app
from app.extensions import db
from app.models import (
    Author, Book, Bookmark, Category, ReadingChallenge, ReadingList,
    ReadingProgress, Recommendation, Review, User, UserChallenge,
)


class ModelTestConfig:
    TESTING = True
    SECRET_KEY = "test-only-secret"
    WTF_CSRF_ENABLED = False
    SQLALCHEMY_DATABASE_URI = (
        "mysql+pymysql://booknest_app:test@127.0.0.1:3306/booknest_db?charset=utf8mb4"
    )


def test_core_models_are_registered():
    app = create_app(ModelTestConfig)
    expected_tables = {
        "users", "books", "authors", "categories", "book_authors",
        "book_categories", "reading_progress", "bookmarks", "reading_lists",
        "reading_list_books", "reviews", "recommendations",
        "reading_challenges", "user_challenges",
    }
    with app.app_context():
        assert expected_tables.issubset(set(db.metadata.tables))


def test_user_model_has_login_fields():
    assert "email" in User.__table__.columns
    assert "password_hash" in User.__table__.columns
    assert "role" in User.__table__.columns


def test_review_rating_has_database_constraint():
    constraint_names = {constraint.name for constraint in Review.__table__.constraints}
    assert "ck_review_rating_range" in constraint_names


def test_catalog_models_are_available():
    assert Book.__tablename__ == "books"
    assert Author.__tablename__ == "authors"
    assert Category.__tablename__ == "categories"
    assert ReadingProgress.__tablename__ == "reading_progress"
    assert Bookmark.__tablename__ == "bookmarks"
    assert ReadingList.__tablename__ == "reading_lists"
    assert Recommendation.__tablename__ == "recommendations"
    assert ReadingChallenge.__tablename__ == "reading_challenges"
    assert UserChallenge.__tablename__ == "user_challenges"
