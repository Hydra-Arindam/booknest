"""Import all models here so Flask-Migrate can discover their metadata."""
from .user import User
from .catalog import Author, Book, Category
from .reading import Bookmark, ReadingList, ReadingProgress
from .community import Recommendation, Review, ReadingChallenge, UserChallenge

__all__ = [
    "User", "Author", "Book", "Category", "Bookmark", "ReadingList",
    "ReadingProgress", "Recommendation", "Review", "ReadingChallenge",
    "UserChallenge",
]
