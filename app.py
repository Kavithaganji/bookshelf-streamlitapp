
import logging
import pandas as pd
import streamlit as st

from src.s3_utils import read_books_from_s3
from src.filters import filter_books
from src.metrics import calculate_metrics

from src.visualizations import (
    ranking_chart,
    publication_trend,
    rating_distribution_pie,
    page_distribution,
    rating_relationship
)


# =====================================================
# 1. LOGGING CONFIGURATION
# =====================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)


# =====================================================
# 2. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="The Story Behind the Shelf",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)



# Portfolio theme: warm paper, midnight ink, teal, coral and gold.
st.markdown("""
<style>
:root {--ink:#203247;--teal:#147D83;--coral:#D36F56;--gold:#C39443;--paper:#F8F7F3;}
.stApp {background:#F8F7F3;color:#203247;}
[data-testid="stHeader"] {background:rgba(248,247,243,.95);}
[data-testid="stAppViewContainer"] {background:#F8F7F3;}
.block-container {max-width:1450px;padding-top:4.75rem;padding-bottom:1.5rem;}
h1,h2,h3 {color:#203247 !important;letter-spacing:-.025em;}
h2,h3 {font-weight:700 !important;}
[data-testid="stCaptionContainer"] {color:#647588;}
[data-testid="stMetric"] {background:#FFFFFF;border:1px solid #E5E9E7;border-radius:16px;
  padding:12px 17px 12px;box-shadow:0 8px 26px rgba(32,50,71,.065);
  border-left:4px solid #147D83;min-height:88px;}
[data-testid="stMetricLabel"] {color:#52677B;font-size:.81rem;font-weight:650;}
[data-testid="stMetricValue"] {color:#203247;font-size:1.65rem;font-weight:750;letter-spacing:-.04em;}
[data-testid="stHorizontalBlock"] {align-items:stretch;}
div[data-testid="stSelectbox"] label,div[data-testid="stMultiSelect"] label {font-weight:650;color:#203247;}
.stButton button {border-radius:10px;border:1px solid #B9CFCD;color:#147D83;font-weight:650;}
.stButton button:hover {background:#E6F2EF;color:#075B60;border-color:#147D83;}
[data-testid="stMultiSelect"] [data-baseweb="select"] > div,
[data-testid="stSelectbox"] [data-baseweb="select"] > div {background:#FFFFFF;border-color:#CADBD8;border-radius:10px;}
[data-testid="stMultiSelect"] [data-baseweb="tag"] {background:#147D83;color:white;}
[data-testid="stMetricDelta"] {color:#147D83;}
[data-baseweb="tab-list"] {background:#EAF0EE;border-radius:12px;padding:5px;gap:8px;}
button[data-baseweb="tab"] {border-radius:9px;font-weight:650;color:#52677B;}
button[data-baseweb="tab"][aria-selected="true"] {background:#FFFFFF;color:#147D83;box-shadow:0 2px 9px #20324716;}
/* Keep Plotly's measured width and height inside its Streamlit wrapper.
   Padding on the outer widget creates a height mismatch and internal scrollbar. */
[data-testid="stPlotlyChart"] {
  background:#FFFFFF;
  border:1px solid #E5E9E7;
  border-radius:16px;
  padding:0 !important;
  margin:0;
  box-sizing:border-box;
  width:100%;
  min-width:0;
  max-width:100%;
  box-shadow:0 6px 20px rgba(32,50,71,.045);
}
[data-testid="stPlotlyChart"] > div {max-width:100%;min-width:0;}
[data-testid="stHorizontalBlock"] > div {min-width:0;}
hr {border-color:#DCE5E3 !important;}
.hero {background:linear-gradient(112deg,#203247 0%,#244E5D 65%,#147D83 115%);
  border-radius:16px;padding:25px 30px 23px;color:white;margin:0 0 14px 0;
  box-shadow:0 16px 36px rgba(32,50,71,.13);}
.hero .eyebrow {color:#F6C777;text-transform:uppercase;letter-spacing:.16em;font-weight:800;font-size:.75rem;margin-bottom:10px;}
.hero h1 {color:white !important;font-size:1.95rem;line-height:1.12;margin:0 0 7px 0;}
.hero .hero-subtitle {color:#F6C777;font-size:1rem;font-weight:650;line-height:1.4;margin:0 0 11px;}
.hero p {color:#E4EDEB;font-size:.90rem;max-width:1040px;line-height:1.55;margin:0;}
.hero .tags {margin-top:10px;display:flex;flex-wrap:wrap;gap:9px;}
.hero .tag {background:#FFFFFF1C;border:1px solid #FFFFFF45;border-radius:100px;padding:4px 10px;
  color:#F3F7F6;font-size:.73rem;font-weight:650;}
.section-kicker {text-transform:uppercase;letter-spacing:.13em;color:#147D83;
  font-size:.74rem;font-weight:800;margin:13px 0 3px 0;}
.story-note {background:#EAF2F0;border-left:4px solid #147D83;padding:15px 19px;
  border-radius:0 12px 12px 0;color:#203247;line-height:1.65;margin:10px 0 20px;}
[data-testid="stSidebar"] {background:#EDF3F1;border-right:1px solid #DCE5E3;}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h2 {font-size:1.2rem;}
[data-testid="stSidebar"] [data-testid="stButton"] button {width:100%;}
@media(max-width:700px) {.hero{padding:22px 18px}.hero h1{font-size:1.75rem}
.block-container{padding-top:4.25rem}}
</style>
""", unsafe_allow_html=True)

# =====================================================
# 3. LOAD AND CACHE DATA FROM S3
# =====================================================

@st.cache_data(ttl=3600, show_spinner=False)
def load_data():

    df = read_books_from_s3()

    required_columns = [
        "book_id",
        "title",
        "author_ids",
        "author_names",
        "author_display",
        "genres",
        "languages",
        "first_publish_year",
        "publication_decade",
        "page_count",
        "book_length_category",
        "average_rating",
        "ratings_count",
        "edition_count",
        "want_to_read_count"
    ]

    missing_columns = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    return df


# =====================================================
# 4. REUSABLE HELPER FUNCTIONS
# =====================================================

def format_number(value, decimals=0):

    if pd.isna(value):
        return "N/A"

    return f"{value:,.{decimals}f}"


def display_chart(chart_function, *args, **kwargs):

    try:

        fig = chart_function(*args, **kwargs)

        if fig is None:

            st.info(
                "Insufficient data for this visualization."
            )

        else:

            st.plotly_chart(
                fig,
                width="stretch",
                theme=None
            )

    except Exception:

        logger.exception(
            "Failed to display chart: %s",
            chart_function.__name__
        )

        st.warning(
            "This visualization is currently unavailable."
        )


# =====================================================
# 5. DASHBOARD HEADER
# =====================================================

st.markdown("""
<div class="hero">
  <div class="eyebrow">Open Library · Interactive Collection Study</div>
  <h1>The Story Behind the Shelf</h1>
  <div class="hero-subtitle">A Data-Driven Journey Through Books, Readers, and Literary Trends</div>
  <p>What makes a book stand out? Explore how literary genres and publication
  periods shape a curated collection—and discover which titles attract attention,
  how reader ratings are distributed, and how publication patterns change over time.
  Hover over the rankings to discover each book's genres and available languages.</p>
</div>
""", unsafe_allow_html=True)

# =====================================================
# 6. READ DATA FROM S3
# =====================================================

try:

    with st.spinner("Loading book collection from AWS S3..."):

        df = load_data()

except Exception:

    logger.exception("Failed to load dataset from S3")

    st.error(
        "Unable to load the book collection. "
        "Please try again later."
    )

    st.stop()


if df.empty:

    st.warning("The dataset contains no book records.")

    st.stop()


# =====================================================
# 7. GLOBAL SIDEBAR FILTERS
# =====================================================

# Empty genre selection and the full year range both mean "all books".
# Reset callbacks run before Streamlit creates the widgets for this rerun.
genre_options = sorted({
    genre for genres in df["genres"] for genre in genres
})
valid_years = pd.to_numeric(df["first_publish_year"], errors="coerce").dropna()
full_year_range = (
    (int(valid_years.min()), int(valid_years.max()))
    if not valid_years.empty else None
)

def reset_filters():
    st.session_state["genre_filter"] = []
    if full_year_range and full_year_range[0] < full_year_range[1]:
        st.session_state["year_filter"] = full_year_range

with st.sidebar:
    st.subheader("🔎 Explore the Collection")
    st.caption("These filters apply to every chart, KPI, and book listing.")
    selected_genres = st.multiselect(
        "Literary Category", options=genre_options,
        default=[], key="genre_filter", placeholder="All genres",
        help="Select one or more literary categories."
    )
    if full_year_range and full_year_range[0] < full_year_range[1]:
        selected_year_range = st.slider(
            "Publication Year",
            min_value=full_year_range[0],
            max_value=full_year_range[1],
            value=full_year_range,
            key="year_filter",
            help="Narrow books by their first publication year. The full range includes books with missing years."
        )
    elif full_year_range:
        selected_year_range = full_year_range
        st.caption(f"Publication Year: {full_year_range[0]} (no range available)")
    else:
        selected_year_range = None
        st.caption("Publication year data unavailable")
    st.button("Reset Filters", on_click=reset_filters, width="stretch")
    st.divider()
    st.caption("Source: Open Library Search API")
    st.caption("Storage: AWS S3 · Parquet")

# =====================================================
# =====================================================
# 8. APPLY GLOBAL FILTERS
# =====================================================

try:
    df_filtered = filter_books(
        df=df,
        selected_genres=selected_genres,
        year_range=(
            selected_year_range
            if selected_year_range != full_year_range else None
        )
    )
except Exception:
    logger.exception("Failed to apply dashboard filters")
    st.error("Unable to apply the selected filters.")
    st.stop()

total_records = df["book_id"].nunique()
filtered_records = df_filtered["book_id"].nunique()

st.sidebar.metric("Matching Books", f"{filtered_records:,}")
st.caption(
    f"Showing {filtered_records:,} of "
    f"{total_records:,} books in the collection."
)

if df_filtered.empty:
    st.warning(
        "No books match the selected filters. "
        "Try adjusting or resetting your filters."
    )
    st.stop()

# =====================================================
# =====================================================
# 9. DYNAMIC KPI CARDS
# =====================================================

st.subheader("Collection at a Glance")

try:

    metrics = calculate_metrics(df_filtered)

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Books",
        format_number(metrics["total_books"]),
        help="Number of distinct literary works."
    )

    col2.metric(
        "Unique Authors",
        format_number(metrics["unique_authors"]),
        help="Number of distinct available author IDs."
    )

    col3.metric(
        "Average Rating",
        format_number(metrics["average_rating"], 2),
        help="Mean of available book-level average ratings."
    )

    col4, col5, col6 = st.columns(3)

    col4.metric(
        "Median Pages",
        format_number(metrics["median_pages"]),
        help="Median page count across books with page data."
    )

    col5.metric(
        "Total Ratings",
        format_number(metrics["total_ratings"]),
        help="Sum of available ratings counts."
    )

    col6.metric(
        "Want to Read",
        format_number(metrics["total_want_to_read"]),
        help="Sum of available want-to-read counts."
    )

except Exception:

    logger.exception("Failed to calculate KPI metrics")

    st.warning(
        "Summary metrics are currently unavailable."
    )


st.divider()


# =====================================================
# 10. DASHBOARD TABS
# =====================================================

tab1, tab2, tab3, tab4 = st.tabs([
    "📊 Collection Overview",
    "📈 Publication Trends",
    "📉 Reader Analytics",
    "📖 Book Explorer"
])

# =====================================================
# TAB 1: COLLECTION OVERVIEW
# =====================================================

with tab1:
    st.subheader("Discover Popular Books and Authors")
    st.markdown(
        "Explore book and author rankings alongside the distribution "
        "of average book ratings."
    )

    # Shared controls stay above both charts so the plots begin at the same level.
    control1, control2, control3 = st.columns([1, 1, 1])

    with control1:
        group_by = st.selectbox(
            "Rank By Entity", options=["Books", "Authors"]
        )

    metric_options = {
        "Total Ratings": "ratings_count",
        "Average Rating": "average_rating",
        "Want to Read": "want_to_read_count",
        "Number of Editions": "edition_count"
    }
    if group_by == "Authors":
        metric_options["Number of Books"] = "book_count"

    with control2:
        selected_metric = st.selectbox(
            "Ranking Metric", options=list(metric_options.keys())
        )

    with control3:
        top_n = st.select_slider(
            "Number of Results", options=[5, 10, 15, 20], value=10
        )

    rank_by = metric_options[selected_metric]
    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

    ranking_col, pie_col = st.columns([1.15, 1], gap="medium", vertical_alignment="top")

    with ranking_col:
        st.markdown("#### Popularity Ranking")
        display_chart(
            ranking_chart, df_filtered, group_by=group_by,
            rank_by=rank_by, top_n=top_n
        )
        if rank_by == "average_rating":
            st.caption(
                "Only books with at least 10 ratings are included "
                "in average-rating rankings."
            )
        if group_by == "Authors":
            st.caption(
                "Co-authored books contribute their full engagement "
                "counts to each credited author. Authors are grouped by name."
            )
        st.caption(
            "Reader engagement reflects Open Library activity, "
            "not commercial book sales."
        )

    with pie_col:
        st.markdown("#### Book Rating Distribution")
        display_chart(rating_distribution_pie, df_filtered)
        st.caption(
            "Percentage of uniquely identified books in each average-rating "
            "range. Unrated books are excluded."
        )



# =====================================================
# TAB 2: PUBLICATION TRENDS
# =====================================================

with tab2:
    st.subheader("Publication Patterns Over Time")
    st.markdown(
        "Examine how books in the selected collection "
        "are distributed across publication periods."
    )
    granularity = st.radio(
        "View Publication Trend By",
        options=["Year", "Decade"], horizontal=True
    )
    display_chart(
        publication_trend, df_filtered, granularity=granularity
    )
    st.caption(
        "Publication counts describe the sampled collection and "
        "should not be interpreted as overall publishing industry trends."
    )


# =====================================================
# TAB 3: READER ANALYTICS
# =====================================================

with tab3:
    st.subheader("Understanding Book Characteristics")

    st.markdown("""
    Investigate the distribution of book lengths,
    and the relationship between book length 
    and average ratings.
    """)

    chart_col1, chart_col2 = st.columns([0.92, 1.08], gap="large", vertical_alignment="top")

    # -------------------------------------------------
    # Chart 3: Book length histogram
    # -------------------------------------------------

    with chart_col1:

        display_chart(
            page_distribution,
            df_filtered
        )

        st.caption(
            "The histogram shows the distribution of "
            "available page counts. The dashed line "
            "represents the median book length."
        )

    # -------------------------------------------------
    # Chart 4: Book length versus reader ratings (scatter)
    # -------------------------------------------------

    with chart_col2:
        display_chart(
            rating_relationship,
            df_filtered
        )

        st.caption(
            "Each bubble represents a book; bubble size shows its number "
            "of ratings. Hover to explore book details."
        )

    st.divider()

    # -------------------------------------------------
    # Additional statistical insight
    # -------------------------------------------------

    try:

        correlation_data = df_filtered[
            ["page_count", "average_rating"]
        ].dropna()

        if (
            len(correlation_data) >= 3
            and correlation_data["page_count"].nunique() > 1
            and correlation_data["average_rating"].nunique() > 1
        ):

            correlation = correlation_data[
                "page_count"
            ].corr(
                correlation_data["average_rating"]
            )

            if pd.notna(correlation):

                if abs(correlation) < 0.3:

                    relationship = "weak"

                elif abs(correlation) < 0.7:

                    relationship = "moderate"

                else:

                    relationship = "strong"

                direction = (
                    "positive"
                    if correlation > 0
                    else "negative"
                )

                if correlation == 0:

                    interpretation = (
                        "No linear correlation was observed."
                    )

                else:

                    interpretation = (
                        f"This indicates a {relationship} "
                        f"{direction} linear relationship,"
                    )

                st.info(
                    f"**Pearson correlation:** "
                    f"{correlation:.2f}. "
                    f"{interpretation} "
                    f"based on values available. "
                    "Correlation does not imply causation."
                )

        else:

            st.caption(
                "Insufficient variation or data "
                "to calculate correlation."
            )

    except Exception:

        logger.exception(
            "Failed to calculate correlation"
        )

        st.caption(
            "Correlation analysis is currently unavailable."
        )


# =====================================================
# TAB 4: BOOK EXPLORER
# =====================================================

with tab4:

    st.markdown('<div class="section-kicker">Details on demand</div>', unsafe_allow_html=True)
    st.subheader("Explore Individual Books")

    st.markdown("""
    Search the filtered collection by book title or
    author name. Discover book details, reader ratings,
    edition counts and links to Open Library.
    """)

    search_col, sort_col = st.columns([2, 1])

    with search_col:

        search_query = st.text_input(
            "Search by Title or Author",
            placeholder="Enter a book title or author name..."
        )

    sort_options = {
        "Most Rated": ("ratings_count", False),
        "Highest Rated": ("average_rating", False),
        "Most Wanted": ("want_to_read_count", False),
        "Newest First": ("first_publish_year", False),
        "Oldest First": ("first_publish_year", True),
        "Title A–Z": ("title", True)
    }

    with sort_col:

        selected_sort = st.selectbox(
            "Sort Books By",
            options=list(sort_options.keys())
        )

    try:

        df_explorer = df_filtered.copy()

        # Apply text search
        if search_query.strip():

            query = search_query.strip()

            title_match = df_explorer["title"].str.contains(
                query,
                case=False,
                regex=False,
                na=False
            )

            author_match = df_explorer[
                "author_display"
            ].str.contains(
                query,
                case=False,
                regex=False,
                na=False
            )

            df_explorer = df_explorer[
                title_match | author_match
            ]

        # Apply sorting
        sort_column, ascending = sort_options[selected_sort]

        df_explorer = df_explorer.sort_values(
            by=sort_column,
            ascending=ascending,
            na_position="last"
        )

        # Convert genre lists to readable text
        df_explorer["genre_display"] = (
            df_explorer["genres"].apply(
                lambda genres: ", ".join(genres)
            )
        )

        # Generate Open Library links if unavailable
        if "book_url" not in df_explorer.columns:

            df_explorer["book_url"] = (
                "https://openlibrary.org/works/"
                + df_explorer["book_id"]
            )

        # Generate cover URLs if unavailable
        if "cover_url" not in df_explorer.columns:

            if "cover_id" in df_explorer.columns:

                df_explorer["cover_url"] = (
                    df_explorer["cover_id"].apply(
                        lambda cover_id:
                        f"https://covers.openlibrary.org/b/id/"
                        f"{int(cover_id)}-M.jpg"
                        if pd.notna(cover_id)
                        else None
                    )
                )

            else:

                df_explorer["cover_url"] = None

        display_columns = [
            "cover_url",
            "title",
            "author_display",
            "genre_display",
            "first_publish_year",
            "page_count",
            "average_rating",
            "ratings_count",
            "want_to_read_count",
            "edition_count",
            "book_url"
        ]

        if df_explorer.empty:

            st.info(
                "No books match your search."
            )

        else:

            st.dataframe(
                df_explorer[display_columns],
                hide_index=True,
                width="stretch",
                height=550,
                column_config={

                    "cover_url": st.column_config.ImageColumn(
                        "Cover",
                        width="small"
                    ),

                    "title": st.column_config.TextColumn(
                        "Book Title",
                        width="large"
                    ),

                    "author_display": (
                        st.column_config.TextColumn(
                            "Author",
                            width="medium"
                        )
                    ),

                    "genre_display": "Genre",

                    "first_publish_year": (
                        st.column_config.NumberColumn(
                            "Year",
                            format="%d"
                        )
                    ),

                    "page_count": (
                        st.column_config.NumberColumn(
                            "Pages",
                            format="%d"
                        )
                    ),

                    "average_rating": (
                        st.column_config.NumberColumn(
                            "Rating",
                            format="%.2f"
                        )
                    ),

                    "ratings_count": "Total Ratings",

                    "want_to_read_count": "Want to Read",

                    "edition_count": "Editions",

                    "book_url": st.column_config.LinkColumn(
                        "Open Library",
                        display_text="View Book"
                    )
                }
            )

            st.caption(
                f"{len(df_explorer):,} books match "
                "your search and selected filters."
            )

    except Exception:

        logger.exception("Failed to display book explorer")

        st.warning(
            "The book explorer is currently unavailable."
        )


# =====================================================
# 11. DYNAMIC SUMMARY AND KEY TAKEAWAYS
# =====================================================

st.divider()
st.subheader("Key Takeaways")

try:

    total_books = df_filtered["book_id"].nunique()

    average_rating = df_filtered["average_rating"].mean()

    median_pages = df_filtered["page_count"].median()

    rated_books = df_filtered.dropna(
        subset=["ratings_count"]
    )

    rated_books = rated_books[
        rated_books["ratings_count"] > 0
    ]

    st.markdown(
        f"The selected collection contains "
        f"**{total_books:,} unique books**."
    )

    if pd.notna(average_rating):

        st.markdown(
            f"The mean book-level rating is "
            f"**{average_rating:.2f} out of 5**, "
            "based on books with available rating data."
        )

    if pd.notna(median_pages):

        st.markdown(
            f"The median book length is "
            f"**{median_pages:,.0f} pages**, "
            "based on books with available page counts."
        )

    if not rated_books.empty:

        most_rated_book = rated_books.sort_values(
            "ratings_count",
            ascending=False
        ).iloc[0]

        st.markdown(
            f"**{most_rated_book['title']}** is the "
            f"most-rated book in the current selection, "
            f"with **{most_rated_book['ratings_count']:,.0f} "
            f"ratings**."
        )

    st.markdown(
        '<div class="story-note"><strong>Reading the story:</strong> '
        'Use the sidebar filters to compare how the ranking, '
        'rating distribution, and publication trend shift together. '
        'These patterns describe a sampled Open Library collection, '
        'not the entire book market.</div>',
        unsafe_allow_html=True
    )

except Exception:

    logger.exception("Failed to generate summary")

    st.warning(
        "The collection summary is currently unavailable."
    )


# =====================================================
# 12. DATA SOURCE AND METHODOLOGY
# =====================================================

with st.expander("About the Data and Methodology"):

    st.markdown("""
    **Data Source**

    The dataset was collected using the
    [Open Library Search API](https://openlibrary.org/dev/docs/api/search).

    **Data Pipeline**

    Book metadata was extracted, cleaned, deduplicated
    and enriched using Python and Pandas. The curated
    dataset is stored in AWS S3 in Parquet format.

    **Data Access**

    The application retrieves the dataset from S3
    at runtime. Streamlit caching reduces repeated
    requests to cloud storage.

    **Analytical Considerations**

    - Each record represents a unique literary work.
    - Books may belong to multiple sampled genres.
    - Language availability refers to available editions.
    - Page counts represent available median edition lengths.
    - Average ratings are calculated across available
      book-level ratings.
    - Missing metadata is excluded from the relevant
      calculations rather than treated as zero.
    - Reader engagement metrics represent Open Library
      activity, not commercial sales.
    - Findings describe the sampled collection and
      cannot be generalized to the entire publishing industry.
    """)


# =====================================================
# 13. FOOTER
# =====================================================

st.divider()

st.caption(
    "The Story Behind the Shelf | "
    "Built with Python, Pandas, Plotly, Streamlit and AWS S3"
)

st.caption(
    "Data provided by Open Library"
)
