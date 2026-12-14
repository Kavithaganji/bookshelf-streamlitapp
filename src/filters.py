import pandas as pd
import logging

logger = logging.getLogger(__name__)


def filter_books(
    df,
    selected_genres=None,
    year_range=None,
    selected_languages=None,
    min_ratings=0,
    selected_lengths=None
):

    try:

        df_filtered = df.copy()

        # Filter by genre
        if selected_genres:

            df_filtered = df_filtered[
                df_filtered["genres"].apply(
                    lambda genres: any(
                        genre in genres
                        for genre in selected_genres
                    )
                )
            ]

        # Filter by publication year
        if year_range:

            df_filtered = df_filtered[
                df_filtered["first_publish_year"].between(
                    year_range[0],
                    year_range[1]
                )
            ]

        # Filter by language
        if selected_languages:

            df_filtered = df_filtered[
                df_filtered["languages"].apply(
                    lambda languages: any(
                        language in languages
                        for language in selected_languages
                    )
                )
            ]

        # Filter by minimum ratings count
        if min_ratings > 0:

            df_filtered = df_filtered[
                df_filtered["ratings_count"].fillna(0)
                >= min_ratings
            ]

        # Filter by book length
        if selected_lengths:

            df_filtered = df_filtered[
                df_filtered["book_length_category"].isin(
                    selected_lengths
                )
            ]

        return df_filtered.copy()

    except Exception:

        logger.exception("Failed to apply dashboard filters")
        raise