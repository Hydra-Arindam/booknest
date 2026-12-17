from sqlalchemy import CheckConstraint, ForeignKey, Index, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..extensions import db
from .associations import reading_list_books
from .mixins import TimestampMixin


class ReadingProgress(TimestampMixin, db.Model):
    __tablename__ = "reading_progress"
    __table_args__ = (
        UniqueConstraint("user_id", "book_id", name="uq_progress_user_book"),
        CheckConstraint("current_page >= 0", name="ck_progress_page_nonnegative"),
        CheckConstraint("progress_percent >= 0 AND progress_percent <= 100", name="ck_progress_percent_range"),
        Index("ix_progress_user_updated", "user_id", "updated_at"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    book_id: Mapped[int] = mapped_column(ForeignKey("books.id", ondelete="CASCADE"), nullable=False)
    current_page: Mapped[int] = mapped_column(nullable=False, default=0, server_default="0")
    progress_percent: Mapped[float] = mapped_column(db.Numeric(5, 2), nullable=False, default=0, server_default="0")
    completed: Mapped[bool] = mapped_column(db.Boolean, nullable=False, default=False, server_default=db.false())
    user = relationship("User", back_populates="reading_progress")
    book = relationship("Book", back_populates="reading_progress")


class Bookmark(TimestampMixin, db.Model):
    __tablename__ = "bookmarks"
    __table_args__ = (
        UniqueConstraint("user_id", "book_id", "page_number", name="uq_bookmark_user_book_page"),
        CheckConstraint("page_number > 0", name="ck_bookmark_page_positive"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    book_id: Mapped[int] = mapped_column(ForeignKey("books.id", ondelete="CASCADE"), nullable=False, index=True)
    page_number: Mapped[int] = mapped_column(nullable=False)
    note: Mapped[str | None] = mapped_column(String(500))
    user = relationship("User", back_populates="bookmarks")
    book = relationship("Book", back_populates="bookmarks")


class ReadingList(TimestampMixin, db.Model):
    __tablename__ = "reading_lists"
    __table_args__ = (Index("ix_reading_lists_user_name", "user_id", "name", unique=True),)
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str | None] = mapped_column(String(500))
    is_public: Mapped[bool] = mapped_column(db.Boolean, nullable=False, default=False, server_default=db.false())
    user = relationship("User", back_populates="reading_lists")
    books = relationship("Book", secondary=reading_list_books, lazy="selectin")
