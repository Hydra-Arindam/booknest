from sqlalchemy import CheckConstraint, ForeignKey, Index, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..extensions import db
from .mixins import TimestampMixin


class Review(TimestampMixin, db.Model):
    __tablename__ = "reviews"
    __table_args__ = (
        UniqueConstraint("user_id", "book_id", name="uq_review_user_book"),
        CheckConstraint("rating >= 1 AND rating <= 5", name="ck_review_rating_range"),
        Index("ix_reviews_book_created", "book_id", "created_at"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    book_id: Mapped[int] = mapped_column(ForeignKey("books.id", ondelete="CASCADE"), nullable=False)
    rating: Mapped[int] = mapped_column(nullable=False)
    title: Mapped[str | None] = mapped_column(String(160))
    body: Mapped[str | None] = mapped_column(Text)
    is_visible: Mapped[bool] = mapped_column(db.Boolean, nullable=False, default=True, server_default=db.true())
    user = relationship("User", back_populates="reviews")
    book = relationship("Book", back_populates="reviews")


class Recommendation(TimestampMixin, db.Model):
    __tablename__ = "recommendations"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    book_id: Mapped[int] = mapped_column(ForeignKey("books.id", ondelete="CASCADE"), nullable=False, index=True)
    reason: Mapped[str | None] = mapped_column(String(500))
    source: Mapped[str] = mapped_column(String(40), nullable=False, default="system", server_default="system")
    is_dismissed: Mapped[bool] = mapped_column(db.Boolean, nullable=False, default=False, server_default=db.false())


class ReadingChallenge(TimestampMixin, db.Model):
    __tablename__ = "reading_challenges"
    __table_args__ = (CheckConstraint("target_books > 0", name="ck_challenge_target_positive"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    target_books: Mapped[int] = mapped_column(nullable=False)
    is_active: Mapped[bool] = mapped_column(db.Boolean, nullable=False, default=True, server_default=db.true())
    participants = relationship("UserChallenge", back_populates="challenge", cascade="all, delete-orphan")


class UserChallenge(TimestampMixin, db.Model):
    __tablename__ = "user_challenges"
    __table_args__ = (
        UniqueConstraint("user_id", "challenge_id", name="uq_user_challenge"),
        CheckConstraint("completed_books >= 0", name="ck_user_challenge_completed_nonnegative"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    challenge_id: Mapped[int] = mapped_column(ForeignKey("reading_challenges.id", ondelete="CASCADE"), nullable=False)
    completed_books: Mapped[int] = mapped_column(nullable=False, default=0, server_default="0")
    is_completed: Mapped[bool] = mapped_column(db.Boolean, nullable=False, default=False, server_default=db.false())
    user = relationship("User", back_populates="challenge_entries")
    challenge = relationship("ReadingChallenge", back_populates="participants")
