from datetime import datetime

from sqlalchemy import CheckConstraint, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..extensions import db
from .associations import book_authors, book_categories
from .mixins import TimestampMixin


class Author(TimestampMixin, db.Model):
    __tablename__ = "authors"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False, index=True)
    biography: Mapped[str | None] = mapped_column(Text)
    books = relationship("Book", secondary=book_authors, back_populates="authors")


class Category(TimestampMixin, db.Model):
    __tablename__ = "categories"
    __table_args__ = (Index("ix_categories_name", "name", unique=True),)
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(80), nullable=False)
    slug: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    description: Mapped[str | None] = mapped_column(String(500))
    books = relationship("Book", secondary=book_categories, back_populates="categories")


class Book(TimestampMixin, db.Model):
    __tablename__ = "books"
    __table_args__ = (
        CheckConstraint("status IN ('draft', 'published', 'archived')", name="ck_books_status"),
        CheckConstraint("page_count IS NULL OR page_count > 0", name="ck_books_page_count"),
        Index("ix_books_status_published", "status", "published_at"),
        Index("ix_books_title", "title"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(240), nullable=False)
    subtitle: Mapped[str | None] = mapped_column(String(240))
    description: Mapped[str | None] = mapped_column(Text)
    isbn: Mapped[str | None] = mapped_column(String(20), unique=True)
    cover_image_path: Mapped[str | None] = mapped_column(String(500))
    pdf_path: Mapped[str | None] = mapped_column(String(500))
    page_count: Mapped[int | None] = mapped_column()
    language: Mapped[str] = mapped_column(String(40), nullable=False, default="English", server_default="English")
    publication_year: Mapped[int | None] = mapped_column()
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="draft", server_default="draft")
    published_at: Mapped[datetime | None] = mapped_column(db.DateTime)

    authors = relationship("Author", secondary=book_authors, back_populates="books")
    categories = relationship("Category", secondary=book_categories, back_populates="books")
    reading_progress = relationship("ReadingProgress", back_populates="book", cascade="all, delete-orphan")
    bookmarks = relationship("Bookmark", back_populates="book", cascade="all, delete-orphan")
    reviews = relationship("Review", back_populates="book", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Book {self.title!r}>"
