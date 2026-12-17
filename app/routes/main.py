from flask import Blueprint, Response, jsonify, render_template
from sqlalchemy import func, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import selectinload

from ..extensions import db
from ..models import Author, Book, Category, ReadingChallenge, Review

main_bp = Blueprint("main", __name__)


@main_bp.get("/")
def index():
    featured_books = []
    categories = []
    active_challenge = None
    stats = {"books": 0, "authors": 0, "reviews": 0}

    try:
        featured_books = (
            db.session.query(Book)
            .options(selectinload(Book.authors), selectinload(Book.categories))
            .filter(Book.status == "published")
            .order_by(Book.published_at.desc(), Book.id.asc())
            .limit(4)
            .all()
        )
        categories = db.session.query(Category).order_by(Category.name.asc()).all()
        active_challenge = (
            db.session.query(ReadingChallenge)
            .filter(ReadingChallenge.is_active.is_(True))
            .order_by(ReadingChallenge.id.desc())
            .first()
        )
        stats = {
            "books": db.session.query(func.count(Book.id)).filter(Book.status == "published").scalar() or 0,
            "authors": db.session.query(func.count(Author.id)).scalar() or 0,
            "reviews": db.session.query(func.count(Review.id)).filter(Review.is_visible.is_(True)).scalar() or 0,
        }
    except SQLAlchemyError:
        db.session.rollback()

    return render_template(
        "home.html",
        featured_books=featured_books,
        categories=categories,
        active_challenge=active_challenge,
        stats=stats,
    )


@main_bp.get("/health")
def health():
    return jsonify(status="ok", service="booknest"), 200


@main_bp.get("/ready")
def ready():
    try:
        db.session.execute(text("SELECT 1"))
    except Exception:
        db.session.rollback()
        return jsonify(status="not_ready", database="unavailable"), 503
    return jsonify(status="ready", database="connected"), 200


@main_bp.get("/favicon.ico")
def favicon():
    return Response(status=204)
