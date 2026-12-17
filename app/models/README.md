# BOOKNEST data model

| Model | Purpose |
|---|---|
| `User` | Reader/admin account and profile |
| `Book` | Catalog entry and stored PDF/cover paths |
| `Author`, `Category` | Reusable catalog metadata |
| `ReadingProgress` | One current reading position per user/book |
| `Bookmark` | Saved page and optional note |
| `ReadingList` | User-owned collections of books |
| `Review` | One rating/review per user/book |
| `Recommendation` | User-specific suggested books and reason/source |
| `ReadingChallenge`, `UserChallenge` | Challenge definition and participant progress |

Many-to-many relationships are normalized into `book_authors`, `book_categories`, and `reading_list_books`. Foreign keys and unique/check constraints protect core data integrity. PDF files themselves are stored outside MySQL; `Book.pdf_path` stores their managed relative path.

All timestamps are stored as UTC-naive `DATETIME` values for consistent MySQL handling. Convert to the user's local timezone only when displaying them.
