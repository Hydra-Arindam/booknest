from datetime import datetime, timezone

from flask import Blueprint, abort, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from sqlalchemy import func
from sqlalchemy.orm import selectinload

from ..extensions import db
from ..models import (
    Author,
    Book,
    Bookmark,
    Category,
    ReadingChallenge,
    ReadingList,
    ReadingProgress,
    Recommendation,
    UserChallenge,
)
from ..services.reader_content import get_book_pages

library_bp = Blueprint("library", __name__)


def _sync_user_challenges(user_id):
    completed_count = (
        db.session.query(func.count(ReadingProgress.id))
        .filter(ReadingProgress.user_id == user_id, ReadingProgress.completed.is_(True))
        .scalar()
        or 0
    )
    entries = (
        db.session.query(UserChallenge)
        .options(selectinload(UserChallenge.challenge))
        .filter(UserChallenge.user_id == user_id)
        .all()
    )
    for entry in entries:
        entry.completed_books = completed_count
        entry.is_completed = completed_count >= entry.challenge.target_books


@library_bp.get("/dashboard")
@login_required
def dashboard():
    progress_items = (
        db.session.query(ReadingProgress)
        .options(selectinload(ReadingProgress.book).selectinload(Book.authors))
        .filter(ReadingProgress.user_id == current_user.id)
        .order_by(ReadingProgress.updated_at.desc())
        .all()
    )
    reading_lists = (
        db.session.query(ReadingList)
        .options(selectinload(ReadingList.books).selectinload(Book.authors))
        .filter(ReadingList.user_id == current_user.id)
        .order_by(ReadingList.created_at.asc())
        .all()
    )
    bookmarks = (
        db.session.query(Bookmark)
        .options(selectinload(Bookmark.book))
        .filter(Bookmark.user_id == current_user.id)
        .order_by(Bookmark.updated_at.desc())
        .all()
    )
    recommendations = (
        db.session.query(Recommendation)
        .filter(Recommendation.user_id == current_user.id, Recommendation.is_dismissed.is_(False))
        .order_by(Recommendation.created_at.desc())
        .all()
    )
    rec_books = {}
    if recommendations:
        book_ids = [r.book_id for r in recommendations]
        for book in (
            db.session.query(Book)
            .options(selectinload(Book.authors))
            .filter(Book.id.in_(book_ids), Book.status == "published")
            .all()
        ):
            rec_books[book.id] = book

    active_challenges = (
        db.session.query(ReadingChallenge)
        .filter(ReadingChallenge.is_active.is_(True))
        .order_by(ReadingChallenge.id.desc())
        .all()
    )
    user_challenges = {
        uc.challenge_id: uc
        for uc in db.session.query(UserChallenge).filter(UserChallenge.user_id == current_user.id).all()
    }

    return render_template(
        "library/dashboard.html",
        progress_items=progress_items,
        reading_lists=reading_lists,
        bookmarks=bookmarks,
        recommendations=recommendations,
        rec_books=rec_books,
        active_challenges=active_challenges,
        user_challenges=user_challenges,
    )


@library_bp.get("/books/<int:book_id>/read")
def reader(book_id):
    book = (
        db.session.query(Book)
        .options(selectinload(Book.authors), selectinload(Book.categories))
        .filter(Book.id == book_id, Book.status == "published")
        .first()
    )
    if not book:
        abort(404)

    pages = get_book_pages(book)
    total_pages = len(pages)

    progress = None
    bookmarks = []
    if current_user.is_authenticated:
        progress = (
            db.session.query(ReadingProgress)
            .filter_by(user_id=current_user.id, book_id=book.id)
            .first()
        )
        bookmarks = (
            db.session.query(Bookmark)
            .filter_by(user_id=current_user.id, book_id=book.id)
            .order_by(Bookmark.page_number.asc())
            .all()
        )

    default_page = progress.current_page if progress and progress.current_page >= 1 else 1
    try:
        current_page = int(request.args.get("page", default_page))
    except (TypeError, ValueError):
        current_page = 1
    current_page = max(1, min(current_page, total_pages))

    return render_template(
        "catalog/reader.html",
        book=book,
        pages=pages,
        total_pages=total_pages,
        current_page=current_page,
        page_content=pages[current_page - 1],
        progress=progress,
        bookmarks=bookmarks,
    )


@library_bp.post("/books/<int:book_id>/progress")
@login_required
def save_progress(book_id):
    book = db.session.query(Book).filter(Book.id == book_id, Book.status == "published").first()
    if not book:
        abort(404)

    pages = get_book_pages(book)
    total_pages = len(pages)

    payload = request.get_json(silent=True) if request.is_json else request.form
    try:
        current_page = int((payload or {}).get("current_page", 1))
    except (TypeError, ValueError):
        current_page = 1
    current_page = max(1, min(current_page, total_pages))
    mark_completed = str((payload or {}).get("completed", "")).lower() in {"1", "true", "yes"}
    if current_page >= total_pages and mark_completed:
        progress_percent = 100.0
        completed = True
    else:
        progress_percent = round((current_page / total_pages) * 100, 2)
        completed = mark_completed or current_page >= total_pages

    progress = (
        db.session.query(ReadingProgress)
        .filter_by(user_id=current_user.id, book_id=book.id)
        .first()
    )
    if not progress:
        progress = ReadingProgress(
            user_id=current_user.id,
            book_id=book.id,
            current_page=current_page,
            progress_percent=progress_percent,
            completed=completed,
        )
        db.session.add(progress)
    else:
        progress.current_page = current_page
        progress.progress_percent = progress_percent
        progress.completed = progress.completed or completed

    db.session.flush()
    _sync_user_challenges(current_user.id)
    db.session.commit()

    if request.is_json or request.accept_mimetypes.best == "application/json":
        return jsonify(
            current_page=progress.current_page,
            progress_percent=float(progress.progress_percent),
            completed=progress.completed,
        )
    flash(f"Saved progress: page {progress.current_page} of {total_pages}.", "success")
    return redirect(url_for("library.reader", book_id=book.id, page=current_page))


@library_bp.post("/books/<int:book_id>/bookmarks")
@login_required
def upsert_bookmark(book_id):
    book = db.session.query(Book).filter(Book.id == book_id, Book.status == "published").first()
    if not book:
        abort(404)

    pages = get_book_pages(book)
    try:
        page_number = int(request.form.get("page_number", 1))
    except (TypeError, ValueError):
        page_number = 1
    page_number = max(1, min(page_number, len(pages)))
    note = (request.form.get("note") or "").strip()[:500] or None

    bookmark = (
        db.session.query(Bookmark)
        .filter_by(user_id=current_user.id, book_id=book.id, page_number=page_number)
        .first()
    )
    if bookmark:
        bookmark.note = note
        flash(f"Updated bookmark on page {page_number}.", "success")
    else:
        db.session.add(
            Bookmark(
                user_id=current_user.id,
                book_id=book.id,
                page_number=page_number,
                note=note,
            )
        )
        flash(f"Bookmarked page {page_number}.", "success")
    db.session.commit()
    return redirect(url_for("library.reader", book_id=book.id, page=page_number))


@library_bp.post("/bookmarks/<int:bookmark_id>/delete")
@login_required
def delete_bookmark(bookmark_id):
    bookmark = db.session.query(Bookmark).filter_by(id=bookmark_id, user_id=current_user.id).first()
    if not bookmark:
        abort(404)
    book_id = bookmark.book_id
    db.session.delete(bookmark)
    db.session.commit()
    flash("Bookmark removed.", "info")
    next_page = request.form.get("next")
    if next_page == "dashboard":
        return redirect(url_for("library.dashboard"))
    return redirect(url_for("library.reader", book_id=book_id))


@library_bp.post("/lists")
@login_required
def create_list():
    name = (request.form.get("name") or "").strip()
    description = (request.form.get("description") or "").strip()[:500] or None
    is_public = request.form.get("is_public") == "1"

    if len(name) < 2 or len(name) > 100:
        flash("Reading list name must be 2–100 characters.", "danger")
        return redirect(url_for("library.dashboard"))

    existing = (
        db.session.query(ReadingList)
        .filter(ReadingList.user_id == current_user.id, ReadingList.name == name)
        .first()
    )
    if existing:
        flash("You already have a reading list with that name.", "warning")
        return redirect(url_for("library.dashboard"))

    reading_list = ReadingList(
        user_id=current_user.id,
        name=name,
        description=description,
        is_public=is_public,
    )
    db.session.add(reading_list)
    db.session.commit()
    flash(f"Created reading list '{name}'.", "success")
    return redirect(url_for("library.dashboard"))


@library_bp.post("/lists/<int:list_id>/books")
@login_required
def manage_list_book(list_id):
    reading_list = db.session.query(ReadingList).filter_by(id=list_id, user_id=current_user.id).first()
    if not reading_list:
        abort(404)

    try:
        book_id = int(request.form.get("book_id", 0))
    except (TypeError, ValueError):
        book_id = 0
    book = db.session.query(Book).filter(Book.id == book_id, Book.status == "published").first()
    if not book:
        abort(404)

    action = request.form.get("action", "add")
    if action == "remove":
        if book in reading_list.books:
            reading_list.books.remove(book)
            db.session.commit()
            flash(f"Removed '{book.title}' from '{reading_list.name}'.", "info")
    else:
        if book not in reading_list.books:
            reading_list.books.append(book)
            db.session.commit()
            flash(f"Added '{book.title}' to '{reading_list.name}'.", "success")
        else:
            flash(f"'{book.title}' is already in '{reading_list.name}'.", "info")

    if request.form.get("next") == "dashboard":
        return redirect(url_for("library.dashboard"))
    return redirect(url_for("catalog.detail", book_id=book.id))


@library_bp.post("/lists/<int:list_id>/delete")
@login_required
def delete_list(list_id):
    reading_list = db.session.query(ReadingList).filter_by(id=list_id, user_id=current_user.id).first()
    if not reading_list:
        abort(404)
    db.session.delete(reading_list)
    db.session.commit()
    flash("Reading list deleted.", "info")
    return redirect(url_for("library.dashboard"))


@library_bp.post("/challenges/<int:challenge_id>/join")
@login_required
def join_challenge(challenge_id):
    challenge = (
        db.session.query(ReadingChallenge)
        .filter(ReadingChallenge.id == challenge_id, ReadingChallenge.is_active.is_(True))
        .first()
    )
    if not challenge:
        abort(404)

    entry = (
        db.session.query(UserChallenge)
        .filter_by(user_id=current_user.id, challenge_id=challenge.id)
        .first()
    )
    if not entry:
        entry = UserChallenge(user_id=current_user.id, challenge_id=challenge.id)
        db.session.add(entry)
        db.session.flush()
        _sync_user_challenges(current_user.id)
        db.session.commit()
        flash(f"Joined '{challenge.title}'!", "success")
    return redirect(url_for("library.dashboard"))


@library_bp.route("/curator", methods=["GET", "POST"])
@login_required
def curator():
    if current_user.role != "admin":
        abort(403)

    categories = db.session.query(Category).order_by(Category.name.asc()).all()
    if request.method == "POST":
        title = (request.form.get("title") or "").strip()
        subtitle = (request.form.get("subtitle") or "").strip()[:240] or None
        author_name = (request.form.get("author_name") or "").strip()
        description = (request.form.get("description") or "").strip()[:2000] or None
        isbn = (request.form.get("isbn") or "").strip()[:20] or None
        category_id = request.form.get("category_id")
        try:
            page_count = max(1, int(request.form.get("page_count") or 4))
        except (TypeError, ValueError):
            page_count = 4
        try:
            pub_year = int(request.form.get("publication_year") or 2026)
        except (TypeError, ValueError):
            pub_year = 2026

        if len(title) < 2 or len(author_name) < 2:
            flash("Title and author name are required.", "danger")
            return render_template("library/curator.html", categories=categories), 400

        if isbn and db.session.query(Book).filter(Book.isbn == isbn).first():
            flash("A book with that ISBN already exists.", "warning")
            return render_template("library/curator.html", categories=categories), 400

        author = db.session.query(Author).filter(Author.name == author_name).first()
        if not author:
            author = Author(name=author_name)
            db.session.add(author)
            db.session.flush()

        book = Book(
            title=title[:240],
            subtitle=subtitle,
            description=description,
            isbn=isbn,
            page_count=page_count,
            publication_year=pub_year,
            status="published",
            published_at=datetime.now(timezone.utc).replace(tzinfo=None),
            authors=[author],
        )
        if category_id:
            cat = db.session.get(Category, int(category_id))
            if cat:
                book.categories.append(cat)

        db.session.add(book)
        db.session.commit()
        flash(f"Published '{book.title}' to the catalog!", "success")
        return redirect(url_for("catalog.detail", book_id=book.id))

    recent_books = (
        db.session.query(Book)
        .options(selectinload(Book.authors))
        .order_by(Book.created_at.desc())
        .limit(10)
        .all()
    )
    return render_template("library/curator.html", categories=categories, recent_books=recent_books)
