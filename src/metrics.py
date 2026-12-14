import pandas as pd
import logging

logger = logging.getLogger(__name__)


def calculate_metrics(df):

    try:

        # Total unique books
        total_books = df["book_id"].nunique()

        # Total unique authors
        unique_authors = len({
            author_id
            for authors in df["author_ids"]
            for author_id in authors
        })

        # Average rating across rated books
        average_rating = df["average_rating"].mean()

        # Median number of pages
        median_pages = df["page_count"].median()

        # Total number of ratings
        total_ratings = df["ratings_count"].sum(
            min_count=1
        )

        # Total want-to-read count
        total_want_to_read = df["want_to_read_count"].sum(
            min_count=1
        )

        metrics = {
            "total_books": total_books,
            "unique_authors": unique_authors,
            "average_rating": average_rating,
            "median_pages": median_pages,
            "total_ratings": total_ratings,
            "total_want_to_read": total_want_to_read
        }

        return metrics

    except Exception:

        logger.exception("Failed to calculate dashboard metrics")
        raise