from ..extensions import db

book_authors = db.Table(
    "book_authors",
    db.Column("book_id", db.ForeignKey("books.id", ondelete="CASCADE"), primary_key=True),
    db.Column("author_id", db.ForeignKey("authors.id", ondelete="CASCADE"), primary_key=True),
)

book_categories = db.Table(
    "book_categories",
    db.Column("book_id", db.ForeignKey("books.id", ondelete="CASCADE"), primary_key=True),
    db.Column("category_id", db.ForeignKey("categories.id", ondelete="CASCADE"), primary_key=True),
)

reading_list_books = db.Table(
    "reading_list_books",
    db.Column("reading_list_id", db.ForeignKey("reading_lists.id", ondelete="CASCADE"), primary_key=True),
    db.Column("book_id", db.ForeignKey("books.id", ondelete="CASCADE"), primary_key=True),
    db.Column("added_at", db.DateTime, nullable=False, server_default=db.func.current_timestamp()),
)
