import pandas as pd
import plotly.express as px
import logging

logger = logging.getLogger(__name__)


# Dashboard color palette
PRIMARY_COLOR = "#147D83"       # comparisons: confident teal
SECONDARY_COLOR = "#5FB3AE"
ACCENT_COLOR = "#C39443"        # gold for reference markers
TREND_COLOR = "#D36F56"         # coral exclusively for publication trends
TEXT_COLOR = "#203247"
BACKGROUND_COLOR = "#FFFFFF"
RATING_PALETTE = ["#D9EFED", "#A6D8D2", "#67B8B3", "#278E91", "#115D68"]


def apply_chart_style(fig, height=400):

    fig.update_layout(
        template="plotly_white",
        autosize=True,
        height=height,
        paper_bgcolor=BACKGROUND_COLOR,
        plot_bgcolor=BACKGROUND_COLOR,
        font=dict(
            family="Arial",
            color=TEXT_COLOR,
            size=12
        ),
        title_font_size=16,
        margin=dict(l=20, r=24, t=55, b=38),
        xaxis=dict(gridcolor="#ECF0F0", zerolinecolor="#DFE8E7"),
        yaxis=dict(gridcolor="#ECF0F0", zerolinecolor="#DFE8E7"),
        hoverlabel=dict(
            bgcolor="white",
            font_size=12
        )
    )

    return fig
LANGUAGE_NAMES = {
    "eng": "English", "fre": "French", "fra": "French", "spa": "Spanish",
    "ger": "German", "deu": "German", "ita": "Italian", "por": "Portuguese",
    "jpn": "Japanese", "chi": "Chinese", "zho": "Chinese", "rus": "Russian",
    "hin": "Hindi", "tel": "Telugu", "ara": "Arabic", "dut": "Dutch",
    "nld": "Dutch"
}


def display_list(values, translate=False):
    """Combine the book-level list values safely for a hover label."""
    items = set()
    for value in values:
        if isinstance(value, (list, tuple, set)) or hasattr(value, "tolist"):
            try:
                current = list(value)
            except TypeError:
                current = []
            for item in current:
                if item is not None and str(item).strip():
                    key = str(item).strip()
                    items.add(LANGUAGE_NAMES.get(key.lower(), key) if translate else key)
    return ", ".join(sorted(items)) if items else "Not available"


def ranking_chart(
    df,
    group_by="Books",
    rank_by="ratings_count",
    top_n=10):

    try:

        df_rank = df.copy()

        metric_labels = {
            "ratings_count": "Total Ratings",
            "average_rating": "Average Rating",
            "want_to_read_count": "Want to Read",
            "edition_count": "Number of Editions",
            "book_count": "Number of Books"
        }

        # Minimum ratings threshold for rating-based ranking
        if rank_by == "average_rating":

            df_rank = df_rank[
                df_rank["ratings_count"].fillna(0) >= 10
            ]

        # Group by author or book
        if group_by == "Authors":

            df_rank = df_rank.explode("author_names")

            df_rank = df_rank.dropna(
                subset=["author_names"]
            )

            group_columns = ["author_names"]
            label_column = "author_names"

        else:

            group_columns = ["book_id", "title"]
            label_column = "title"

        # Calculate ranking metric
        if rank_by == "average_rating":

            ranking = (
                df_rank.groupby(group_columns)[rank_by]
                .mean()
            )

        elif rank_by == "book_count":

            ranking = (
                df_rank.groupby(group_columns)["book_id"]
                .nunique()
            )

        else:

            ranking = (
                df_rank.groupby(group_columns)[rank_by]
                .sum(min_count=1)
            )

        # Select top N records
        ranking = (
            ranking.dropna()
            .nlargest(top_n)
            .sort_values(ascending=True)
            .reset_index(name="value")
        )

        if ranking.empty:
            return None

        # Aggregate book metadata at the same grouping level as the ranking.
        # For author rankings, genres and languages span the author's ranked books.
        metadata = (
            df_rank.groupby(group_columns, dropna=True)
            .agg(
                genres_hover=("genres", lambda values: display_list(values))
                #,languages_hover=("languages", lambda values: display_list(values, translate=True))
            )
            .reset_index()
        )
        ranking = ranking.merge(metadata, on=group_columns, how="left")

        # Keep axis labels compact; show the complete title and ID on hover.
        if group_by == "Books":
            ranking["full_label"] = (
                ranking["title"].astype(str)
                + " (" + ranking["book_id"].astype(str) + ")"
            )
            ranking["book_label"] = ranking["title"].astype(str).apply(
                lambda title: title if len(title) <= 28 else title[:27] + "…"
            )
            # Duplicate abbreviated titles must remain distinct Plotly categories.
            duplicate_labels = ranking["book_label"].duplicated(keep=False)
            ranking.loc[duplicate_labels, "book_label"] = (
                ranking.loc[duplicate_labels, "book_label"] + " ["
                + ranking.loc[duplicate_labels, "book_id"].astype(str) + "]"
            )
            label_column = "book_label"
        else:
            ranking["full_label"] = ranking["author_names"].astype(str)

        metric_label = metric_labels.get(
            rank_by,
            rank_by
        )

        # Create horizontal bar chart
        fig = px.bar(
            ranking,
            x="value",
            y=label_column,
            orientation="h",
            text_auto=".3s",
            title=f"Top {top_n} {group_by} by {metric_label}",
            labels={
                "value": metric_label,
                label_column: group_by
            },
            color_discrete_sequence=[PRIMARY_COLOR],
            custom_data=["full_label", "genres_hover"]
        )

        value_format = ",.2f" if rank_by == "average_rating" else ",.0f"
        fig.update_traces(
            textposition="outside",
            cliponaxis=False,
            hovertemplate=(
                "<b>%{customdata[0]}</b><br>"
                + metric_label + ": %{x:" + value_format + "}<br>"
                + "Genres: %{customdata[1]}"
            )
        )

        fig.update_yaxes(
            categoryorder="array",
            categoryarray=ranking[label_column].tolist()
        )

        fig = apply_chart_style(fig, height=455)
        fig.update_layout(
            margin=dict(l=125, r=32, t=50, b=45),
            uniformtext_minsize=9,
            uniformtext_mode="hide",
        )
        fig.update_yaxes(title_text=None, automargin=True, tickfont_size=10)
        fig.update_xaxes(automargin=True)
        return fig

    except Exception:

        logger.exception("Failed to generate ranking chart")
        raise

def publication_trend(df, granularity="Year"):

    try:

        if granularity == "Decade":

            period_column = "publication_decade"

        else:

            period_column = "first_publish_year"

        trend = (
            df.dropna(subset=[period_column])
            .groupby(period_column)["book_id"]
            .nunique()
            .reset_index(name="book_count")
            .sort_values(period_column)
        )

        if trend.empty:
            return None

        trend[period_column] = (
            trend[period_column].astype(int)
        )

        fig = px.line(
            trend,
            x=period_column,
            y="book_count",
            markers=True,
            title=f"Book Publications by {granularity}",
            labels={
                period_column: f"Publication {granularity}",
                "book_count": "Number of Books"
            },
            color_discrete_sequence=[PRIMARY_COLOR]
        )

        fig.update_traces(
            line=dict(width=3, color=TREND_COLOR),
            marker=dict(size=7, color=TREND_COLOR)
        )

        fig.update_xaxes(
            tickformat="d"
        )

        return apply_chart_style(fig)

    except Exception:

        logger.exception("Failed to generate publication trend")
        raise

def page_distribution(df):

    try:

        df_pages = df.dropna(
            subset=["page_count"]
        )

        df_pages = df_pages[
            df_pages["page_count"] > 0
        ]

        if df_pages.empty:
            return None

        fig = px.histogram(
            df_pages,
            x="page_count",
            nbins=30,
            title="Distribution of Book Lengths",
            labels={
                "page_count": "Number of Pages",
                "count": "Number of Books"
            },
            color_discrete_sequence=[PRIMARY_COLOR]
        )

        fig.update_layout(
            bargap=0.05
        )

        fig.update_yaxes(
            title_text="Number of Books"
        )

        # Add median reference line
        median_pages = df_pages["page_count"].median()

        fig.add_vline(
            x=median_pages,
            line_dash="dash",
            line_color=ACCENT_COLOR,
            annotation_text=f"Median: {median_pages:.0f}",
            annotation_position="top right"
        )

        fig = apply_chart_style(fig, height=525)
        fig.update_layout(margin=dict(l=24, r=20, t=55, b=40))
        fig.update_xaxes(automargin=True)
        fig.update_yaxes(automargin=True)
        return fig

    except Exception:

        logger.exception("Failed to generate page distribution")
        raise
    
def rating_relationship(df):

    try:

        df_scatter = df.dropna(
            subset=[
                "page_count",
                "average_rating",
                "ratings_count"
            ]
        ).copy()

        df_scatter = df_scatter[
            (df_scatter["ratings_count"] > 0)
            & (df_scatter["page_count"] > 0)
        ]

        if df_scatter.empty:
            return None

        # Convert genre list to readable text
        df_scatter["genre_display"] = (
            df_scatter["genres"].apply(
                lambda genres: ", ".join(genres)
            )
        )

        fig = px.scatter(
            df_scatter,
            x="page_count",
            y="average_rating",
            size="ratings_count",
            hover_name="title",
            hover_data={
                "author_display": True,
                "genre_display": True,
                "first_publish_year": True,
                "ratings_count": True,
                "page_count": True,
                "average_rating": ":.2f"
            },
            size_max=35,
            opacity=0.65,
            title="Book Length vs. Average Rating",
            labels={
                "page_count": "Number of Pages",
                "average_rating": "Average Rating",
                "ratings_count": "Number of Ratings",
                "author_display": "Author",
                "genre_display": "Genre",
                "first_publish_year": "Publication Year"
            },
            color_discrete_sequence=[PRIMARY_COLOR]
        )

        fig.update_yaxes(
            range=[1, 5.1]
        )

        fig = apply_chart_style(fig, height=525)
        fig.update_layout(margin=dict(l=24, r=20, t=55, b=40))
        fig.update_xaxes(automargin=True)
        fig.update_yaxes(automargin=True)
        return fig

    except Exception:

        logger.exception("Failed to generate rating scatter plot")
        raise

def rating_boxplot(df):

    try:

        df_box = df.dropna(
            subset=[
                "publication_decade",
                "average_rating"
            ]
        ).copy()

        if df_box.empty:
            return None

        df_box = df_box.sort_values(
            "publication_decade"
        )

        df_box["decade_label"] = (
            df_box["publication_decade"]
            .astype(int)
            .astype(str)
            + "s"
        )

        decade_order = (
            df_box["decade_label"]
            .unique()
            .tolist()
        )

        fig = px.box(
            df_box,
            x="decade_label",
            y="average_rating",
            points="outliers",
            hover_name="title",
            category_orders={
                "decade_label": decade_order
            },
            title="Rating Distribution by Publication Decade",
            labels={
                "decade_label": "Publication Decade",
                "average_rating": "Average Rating"
            },
            color_discrete_sequence=[PRIMARY_COLOR]
        )

        fig.update_yaxes(
            range=[1, 5.1]
        )

        return apply_chart_style(fig)

    except Exception:

        logger.exception("Failed to generate rating box plot")
        raise

def rating_distribution_pie(df):
    """Share of distinct books by average book-level rating band."""
    try:
        rated = df[["book_id", "average_rating"]].copy()
        rated["average_rating"] = pd.to_numeric(
            rated["average_rating"], errors="coerce"
        )
        rated = rated.dropna(subset=["book_id", "average_rating"])
        rated = rated[
            rated["average_rating"].between(0, 5, inclusive="both")
        ].drop_duplicates(subset=["book_id"])
        if rated.empty:
            return None

        labels = ["0–3 stars", "3–3.5 stars", "3.5–4 stars",
                  "4–4.5 stars", "4.5–5 stars"]
        rated["rating_band"] = pd.cut(
            rated["average_rating"],
            bins=[0, 3, 3.5, 4, 4.5, 5],
            labels=labels,
            include_lowest=True
        )
        counts = (
            rated["rating_band"].value_counts(sort=False)
            .rename_axis("rating_band")
            .reset_index(name="book_count")
        )
        counts = counts[counts["book_count"] > 0]
        if counts.empty:
            return None

        fig = px.pie(
            counts,
            names="rating_band",
            values="book_count",
            hole=0.55,
            color_discrete_sequence=RATING_PALETTE,
        )
        # Keep text off the slices to avoid clipping at narrow column widths.
        # The compact legend carries rating bands; hover shows exact counts.
        fig.update_traces(
            textinfo="percent",
            textposition="inside",
            textfont_size=12,
            hovertemplate=(
                "%{label}<br>%{value} books (%{percent})<extra></extra>"
            ),
            sort=False,
            domain=dict(x=[0.08, 0.92], y=[0.22, 0.98]),
        )
        fig = apply_chart_style(fig, height=455)
        fig.update_layout(
            title=dict(text="Books by Average Rating", x=0.05, xanchor="left"),
            showlegend=True,
            legend=dict(
                orientation="h",
                x=0.5, xanchor="center",
                y=-0.02, yanchor="top",
                font=dict(size=10),
                title_text="",
            ),
            margin=dict(l=12, r=12, t=50, b=58),
            autosize=True,
        )
        return fig

    except Exception:
        logger.exception("Failed to generate rating distribution pie chart")
        raise
