from flask import Blueprint, abort, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from sqlalchemy import func, or_
from sqlalchemy.orm import selectinload

from ..extensions import db
from ..models import Author, Book, Category, ReadingList, ReadingProgress, Review

catalog_bp = Blueprint("catalog", __name__)


def _rating_summary(book_id):
    avg, count = (
        db.session.query(func.avg(Review.rating), func.count(Review.id))
        .filter(Review.book_id == book_id, Review.is_visible.is_(True))
        .first()
    )
    return round(float(avg), 1) if avg is not None else None, int(count or 0)


def _filtered_books_query(q_text="", category_slug="", sort="newest"):
    query = (
        db.session.query(Book)
        .options(selectinload(Book.authors), selectinload(Book.categories))
        .filter(Book.status == "published")
    )
    if q_text:
        pattern = f"%{q_text}%"
        query = query.filter(
            or_(
                Book.title.ilike(pattern),
                Book.subtitle.ilike(pattern),
                Book.isbn.ilike(pattern),
                Book.authors.any(Author.name.ilike(pattern)),
            )
        )
    if category_slug:
        query = query.filter(Book.categories.any(Category.slug == category_slug))

    if sort == "title":
        query = query.order_by(Book.title.asc())
    elif sort == "oldest":
        query = query.order_by(Book.publication_year.asc(), Book.id.asc())
    else:
        query = query.order_by(Book.published_at.desc(), Book.id.desc())
    return query


@catalog_bp.get("/books")
def browse():
    q_text = (request.args.get("q") or "").strip()
    category_slug = (request.args.get("category") or "").strip()
    sort = (request.args.get("sort") or "newest").strip()

    books = _filtered_books_query(q_text=q_text, category_slug=category_slug, sort=sort).all()
    categories = db.session.query(Category).order_by(Category.name.asc()).all()

    rating_rows = (
        db.session.query(Review.book_id, func.avg(Review.rating), func.count(Review.id))
        .filter(Review.is_visible.is_(True))
        .group_by(Review.book_id)
        .all()
    )
    ratings = {
        book_id: (round(float(avg), 1), int(cnt))
        for book_id, avg, cnt in rating_rows
    }

    if sort == "rating":
        books.sort(key=lambda b: (ratings.get(b.id, (0.0, 0))[0], ratings.get(b.id, (0.0, 0))[1]), reverse=True)

    return render_template(
        "catalog/books.html",
        books=books,
        categories=categories,
        ratings=ratings,
        q=q_text,
        selected_category=category_slug,
        sort=sort,
    )


@catalog_bp.get("/books/<int:book_id>")
def detail(book_id):
    book = (
        db.session.query(Book)
        .options(selectinload(Book.authors), selectinload(Book.categories))
        .filter(Book.id == book_id, Book.status == "published")
        .first()
    )
    if not book:
        abort(404)

    reviews = (
        db.session.query(Review)
        .options(selectinload(Review.user))
        .filter(Review.book_id == book.id, Review.is_visible.is_(True))
        .order_by(Review.updated_at.desc())
        .all()
    )
    avg_rating, review_count = _rating_summary(book.id)

    user_progress = None
    user_review = None
    user_lists = []
    if current_user.is_authenticated:
        user_progress = (
            db.session.query(ReadingProgress)
            .filter_by(user_id=current_user.id, book_id=book.id)
            .first()
        )
        user_review = (
            db.session.query(Review)
            .filter_by(user_id=current_user.id, book_id=book.id)
            .first()
        )
        user_lists = (
            db.session.query(ReadingList)
            .filter_by(user_id=current_user.id)
            .order_by(ReadingList.name.asc())
            .all()
        )

    return render_template(
        "catalog/detail.html",
        book=book,
        reviews=reviews,
        avg_rating=avg_rating,
        review_count=review_count,
        user_progress=user_progress,
        user_review=user_review,
        user_lists=user_lists,
    )


@catalog_bp.post("/books/<int:book_id>/reviews")
@login_required
def upsert_review(book_id):
    book = db.session.query(Book).filter(Book.id == book_id, Book.status == "published").first()
    if not book:
        abort(404)

    try:
        rating = int(request.form.get("rating", 0))
    except (TypeError, ValueError):
        rating = 0
    if rating < 1 or rating > 5:
        flash("Rating must be between 1 and 5 stars.", "danger")
        return redirect(url_for("catalog.detail", book_id=book.id))

    title = (request.form.get("title") or "").strip()[:160] or None
    body = (request.form.get("body") or "").strip()[:2000] or None

    review = db.session.query(Review).filter_by(user_id=current_user.id, book_id=book.id).first()
    if review:
        review.rating = rating
        review.title = title
        review.body = body
        flash("Your review has been updated.", "success")
    else:
        review = Review(
            user_id=current_user.id,
            book_id=book.id,
            rating=rating,
            title=title,
            body=body,
        )
        db.session.add(review)
        flash("Thank you for sharing your review!", "success")

    db.session.commit()
    return redirect(url_for("catalog.detail", book_id=book.id))


@catalog_bp.post("/books/<int:book_id>/reviews/delete")
@login_required
def delete_review(book_id):
    review = db.session.query(Review).filter_by(user_id=current_user.id, book_id=book_id).first()
    if review:
        db.session.delete(review)
        db.session.commit()
        flash("Your review was removed.", "info")
    return redirect(url_for("catalog.detail", book_id=book_id))


@catalog_bp.get("/api/books")
def api_books():
    q_text = (request.args.get("q") or "").strip()
    category_slug = (request.args.get("category") or "").strip()
    books = _filtered_books_query(q_text=q_text, category_slug=category_slug).all()
    return jsonify(
        books=[
            {
                "id": b.id,
                "title": b.title,
                "subtitle": b.subtitle,
                "isbn": b.isbn,
                "language": b.language,
                "page_count": b.page_count,
                "publication_year": b.publication_year,
                "authors": [a.name for a in b.authors],
                "categories": [{"name": c.name, "slug": c.slug} for c in b.categories],
            }
            for b in books
        ]
    )


@catalog_bp.get("/api/books/<int:book_id>")
def api_book_detail(book_id):
    book = (
        db.session.query(Book)
        .options(selectinload(Book.authors), selectinload(Book.categories))
        .filter(Book.id == book_id, Book.status == "published")
        .first()
    )
    if not book:
        return jsonify(error="Book not found"), 404
    avg_rating, review_count = _rating_summary(book.id)
    return jsonify(
        id=book.id,
        title=book.title,
        subtitle=book.subtitle,
        description=book.description,
        isbn=book.isbn,
        language=book.language,
        page_count=book.page_count,
        publication_year=book.publication_year,
        authors=[a.name for a in book.authors],
        categories=[{"name": c.name, "slug": c.slug} for c in book.categories],
        average_rating=avg_rating,
        review_count=review_count,
    )
