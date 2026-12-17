"""Book reader content and page rendering helpers."""

BOOK_PAGES = {
    "The Art of Quiet Thinking": [
        {
            "chapter": "Chapter 1 · Entering the Quiet Room",
            "paragraphs": [
                "Modern life rewards speed, yet understanding arrives at walking pace. When we step away from constant notifications, our attention settles like sediment in clear water.",
                "Every serious reader knows the moment a page stops feeling like ink on paper and begins to feel like a conversation across decades. That shift requires one scarce resource: unhurried focus.",
                "In this opening chapter, we explore how deliberate reading habits rebuild our capacity for deep thought—starting with twenty uninterrupted minutes each morning.",
            ],
        },
        {
            "chapter": "Chapter 2 · Notes in the Margin",
            "paragraphs": [
                "A book read passively fades by the end of the week. A book read with questions in the margin becomes part of how you see the world.",
                "Underline sparingly. Instead of highlighting entire paragraphs, write a single sentence in your own words explaining why an idea surprised you or challenged an assumption.",
                "Over time, those brief margin notes form an intellectual autobiography—a map of the questions you cared about most.",
            ],
        },
        {
            "chapter": "Chapter 3 · Connecting Ideas Across Shelves",
            "paragraphs": [
                "Breakthroughs rarely happen inside a single discipline. Biologists borrow metaphors from architecture; software engineers borrow resilience patterns from urban planning.",
                "Keep a reading list that intentionally mixes genres: pair a technical treatise with a nineteenth-century novel, or follow a history book with a collection of essays.",
                "When you finish a chapter, pause to ask: what other book in my library agrees with this—or argues against it?",
            ],
        },
        {
            "chapter": "Chapter 4 · Carrying Clarity Forward",
            "paragraphs": [
                "The goal of quiet thinking is not isolation, but better presence when you return to the noisy world.",
                "Share one insight a week with a friend or reading community. Teaching an idea aloud reveals what you truly grasped and where another perspective deepens the picture.",
                "Close the cover slowly, leave a bookmark where curiosity struck, and return tomorrow.",
            ],
        },
    ],
}


def get_book_pages(book):
    """Return structured readable pages for a book."""
    if book.title in BOOK_PAGES:
        return BOOK_PAGES[book.title]

    total = max(3, min(book.page_count or 4, 5))
    authors = ", ".join(a.name for a in book.authors) or "BOOKNEST Press"
    categories = ", ".join(c.name for c in book.categories) or "General"
    summary = book.description or "An engaging work curated in the BOOKNEST digital library."

    pages = [
        {
            "chapter": f"Preface · {book.title}",
            "paragraphs": [
                summary,
                f"Written by {authors} and shelved under {categories}, this edition is formatted for distraction-free reading on any screen.",
                "Use the page controls below to move through the sample chapters, save bookmarks with personal notes, and track your reading progress automatically.",
            ],
        }
    ]
    for page_idx in range(2, total + 1):
        pages.append(
            {
                "chapter": f"Section {page_idx - 1} · Reading Notes & Reflections",
                "paragraphs": [
                    f"Page {page_idx} of {total} in {book.title}. Good books invite you to slow down, examine each premise, and compare it against your own experience.",
                    f"As {authors} develops the central theme, pay close attention to how early observations connect to the turning points later in the text.",
                    "Try adding a bookmark on this page with a short takeaway, or leave a review from the book detail page once you finish reading.",
                ],
            }
        )
    return pages
