
import streamlit as st
import pandas as pd
import numpy as np
import duckdb
import plotly.express as px
import plotly.graph_objects as go
import joblib
import json
import sklearn

from pathlib import Path


# ============================================================
# 1. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="TMDB Movie Analytics",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

PROJECT_PATH = Path(__file__).resolve().parent

DB_FILE = PROJECT_PATH / "database" / "movies.duckdb"

MODELS_PATH = PROJECT_PATH / "models"
REPORTS_PATH = PROJECT_PATH / "reports"
ML_RESULTS_PATH = REPORTS_PATH / "ml_results"
FIGURES_PATH = REPORTS_PATH / "figures"

COLORS = [
    "#6366F1",
    "#14B8A6",
    "#F59E0B",
    "#EF4444",
    "#8B5CF6",
    "#38BDF8"
]


# ============================================================
# 2. CUSTOM DESIGN
# ============================================================

st.markdown("""
<style>

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1500px;
}

[data-testid="stMetric"] {
    border: 1px solid rgba(128, 128, 128, 0.25);
    padding: 20px;
    border-radius: 12px;
}

[data-testid="stMetricValue"] {
    font-weight: 700;
}

h1 {
    letter-spacing: -1px;
}

h2, h3 {
    letter-spacing: -0.4px;
}

</style>
""", unsafe_allow_html=True)


# ============================================================
# 3. DATA LOADING
# ============================================================

@st.cache_data
def load_database(database_path, modified_time):

    with duckdb.connect(
        str(database_path),
        read_only=True
    ) as con:

        movies = con.execute(
            "SELECT * FROM movies"
        ).df()

        genres = con.execute(
            "SELECT * FROM genres"
        ).df()

        movie_genres = con.execute(
            "SELECT * FROM movie_genres"
        ).df()

    return movies, genres, movie_genres


@st.cache_resource
def load_model(model_path, features_path, metadata_path):

    model = joblib.load(model_path)

    features = joblib.load(features_path)

    with open(
        metadata_path,
        "r",
        encoding="utf-8"
    ) as file:

        metadata = json.load(file)

    return model, features, metadata


@st.cache_data
def load_csv(path, modified_time):
    return pd.read_csv(path)


def read_result(filename):

    path = ML_RESULTS_PATH / filename

    return load_csv(
        str(path),
        path.stat().st_mtime_ns
    )


if not DB_FILE.exists():

    st.error("Database file not found.")
    st.stop()


try:

    movies, genres, movie_genres = load_database(
        str(DB_FILE),
        DB_FILE.stat().st_mtime_ns
    )

except Exception as error:

    st.error(
        "Could not open the database. "
        "Please disconnect DBeaver and try again."
    )

    st.code(str(error))
    st.stop()


# ============================================================
# 4. DATA PREPARATION
# ============================================================

movies["financial_performance"] = (
    movies["financial_performance"].replace(
        "Unknown",
        "Insufficient Financial Data"
    )
)

movies["release_date"] = pd.to_datetime(
    movies["release_date"],
    errors="coerce"
)

movies["budget_millions"] = (
    movies["budget"] / 1_000_000
)

movies["revenue_millions"] = (
    movies["revenue"] / 1_000_000
)

movies["profit_millions"] = (
    movies["profit"] / 1_000_000
)

genre_data = movie_genres.merge(
    genres,
    on="genre_id",
    how="inner"
)

genre_data = genre_data.merge(
    movies,
    on="movie_id",
    how="inner"
)

genre_names = sorted(
    genres["genre_name"].tolist()
)

min_year = int(
    movies["release_year"].min()
)

max_year = int(
    movies["release_year"].max()
)


# ============================================================
# 5. HELPER FUNCTIONS
# ============================================================

def format_money(value):

    if pd.isna(value):
        return "N/A"

    sign = "-" if value < 0 else ""
    value = abs(value)

    if value >= 1_000_000_000:
        return f"{sign}${value / 1_000_000_000:.2f}B"

    if value >= 1_000_000:
        return f"{sign}${value / 1_000_000:.2f}M"

    if value >= 1_000:
        return f"{sign}${value / 1_000:.2f}K"

    return f"{sign}${value:,.2f}"


def display_chart(fig):

    fig.update_layout(
        font=dict(size=13),
        margin=dict(l=20, r=20, t=60, b=30),
        legend_title_text=""
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )


def financial_subset(data):

    return data[
        data["has_financial_data"] == True
    ].copy()


def download_csv(data, filename, key):

    st.download_button(
        label="Download CSV",
        data=data.to_csv(index=False).encode("utf-8"),
        file_name=filename,
        mime="text/csv",
        key=key
    )


# ============================================================
# 6. SIDEBAR NAVIGATION
# ============================================================

st.sidebar.title("🎬 TMDB Analytics")

st.sidebar.caption(
    "Introduction to Data Mining and Storage"
)

st.sidebar.divider()

page = st.sidebar.radio(
    "Navigation",
    [
        "Overview",
        "Movie Explorer",
        "Genre Analysis",
        "Financial Analysis",
        "Revenue Prediction",
        "Model Evaluation"
    ]
)

st.sidebar.divider()


# ============================================================
# 7. GLOBAL FILTERS
# ============================================================

filtered_movies = movies.copy()

if page in [
    "Overview",
    "Movie Explorer",
    "Genre Analysis",
    "Financial Analysis"
]:

    st.sidebar.subheader("Filters")

    year_range = st.sidebar.slider(
        "Release year",
        min_value=min_year,
        max_value=max_year,
        value=(min_year, max_year)
    )

    selected_genres = st.sidebar.multiselect(
        "Genres",
        genre_names
    )

    minimum_rating = st.sidebar.slider(
        "Minimum rating",
        min_value=0.0,
        max_value=10.0,
        value=0.0,
        step=0.5
    )

    complete_financial_only = st.sidebar.checkbox(
        "Complete financial data only",
        value=False
    )

    if year_range != (min_year, max_year):

        filtered_movies = filtered_movies[
            filtered_movies["release_year"].between(
                year_range[0],
                year_range[1]
            )
        ]

    if minimum_rating > 0:

        filtered_movies = filtered_movies[
            filtered_movies["vote_average"]
            >= minimum_rating
        ]

    if selected_genres:

        selected_ids = genre_data.loc[
            genre_data["genre_name"].isin(
                selected_genres
            ),
            "movie_id"
        ].unique()

        filtered_movies = filtered_movies[
            filtered_movies["movie_id"].isin(
                selected_ids
            )
        ]

    if complete_financial_only:

        filtered_movies = financial_subset(
            filtered_movies
        )

    st.sidebar.metric(
        "Filtered movies",
        f"{len(filtered_movies):,}"
    )

    if filtered_movies.empty:

        st.warning(
            "No movies match the selected filters."
        )

        st.stop()


filtered_financial = financial_subset(
    filtered_movies
)

filtered_genre_data = genre_data[
    genre_data["movie_id"].isin(
        filtered_movies["movie_id"]
    )
].copy()


st.sidebar.divider()

st.sidebar.caption(
    "Data source: TMDB 5000 Movie Dataset"
)

st.sidebar.caption(
    "Database: DuckDB"
)

st.sidebar.caption(
    "Academic data mining project"
)


# ============================================================
# 8. OVERVIEW PAGE
# ============================================================

if page == "Overview":

    st.title("🎬 Movie Analytics Dashboard")

    st.info(
        "This historical dataset contains movie releases "
        "up to 2017. The number of movies per year represents "
        "dataset coverage, not total global film production."
    )

    st.write(
        "Explore historical movie data, financial performance, "
        "genre trends and machine learning predictions."
    )

    st.divider()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Movies",
        f"{len(filtered_movies):,}"
    )

    col2.metric(
        "Average Rating",
        f"{filtered_movies['vote_average'].mean():.2f}/10"
        if filtered_movies["vote_average"].notna().any()
        else "N/A"
    )

    col3.metric(
        "Average Revenue",
        format_money(
            filtered_movies["revenue"].mean()
        )
    )

    col4.metric(
        "Financial Records",
        f"{len(filtered_financial):,}"
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Unique Genres",
        filtered_genre_data["genre_name"].nunique()
    )

    col2.metric(
        "Average Budget",
        format_money(
            filtered_movies["budget"].mean()
        )
    )

    col3.metric(
        "Average Runtime",
        f"{filtered_movies['runtime'].mean():.1f} min"
        if filtered_movies["runtime"].notna().any()
        else "N/A"
    )

    col4.metric(
        "Financial Coverage",
        f"{len(filtered_financial) / len(filtered_movies) * 100:.1f}%"
    )

    st.divider()

    left, right = st.columns(2)

    with left:

        year_counts = (
            filtered_movies
            .dropna(subset=["release_year"])
            .groupby("release_year")
            .size()
            .reset_index(name="Movie Count")
        )

        fig = px.line(
            year_counts,
            x="release_year",
            y="Movie Count",
            title="Number of Movies in the Dataset by Release Year",
            markers=True,
            labels={"release_year": "Release Year"},
            color_discrete_sequence=COLORS
        )

        display_chart(fig)

    with right:

        genre_counts = (
            filtered_genre_data["genre_name"]
            .value_counts()
            .reset_index()
        )

        genre_counts.columns = [
            "Genre",
            "Movie Count"
        ]

        fig = px.bar(
            genre_counts.head(12),
            x="Movie Count",
            y="Genre",
            orientation="h",
            title="Most Common Movie Genres",
            color="Movie Count",
            color_continuous_scale="Teal"
        )

        fig.update_layout(
            yaxis=dict(autorange="reversed")
        )

        display_chart(fig)

    left, right = st.columns(2)

    with left:

        fig = px.histogram(
            filtered_movies.dropna(
                subset=["vote_average"]
            ),
            x="vote_average",
            nbins=30,
            title="Movie Rating Distribution",
            labels={
                "vote_average": "Average Rating"
            },
            color_discrete_sequence=COLORS
        )

        display_chart(fig)

    with right:

        performance = (
            filtered_movies["financial_performance"]
            .value_counts()
            .reset_index()
        )

        performance.columns = [
            "Category",
            "Movie Count"
        ]

        fig = px.pie(
            performance,
            names="Category",
            values="Movie Count",
            hole=0.5,
            title="Financial Performance",
            color_discrete_sequence=COLORS
        )

        display_chart(fig)

    st.subheader("Highest-Grossing Movies")

    top_movies = (
        filtered_movies
        .dropna(subset=["revenue"])
        .nlargest(10, "revenue")
    )

    st.dataframe(
        top_movies[
            [
                "title",
                "release_year",
                "budget",
                "revenue",
                "vote_average"
            ]
        ],
        width="stretch",
        hide_index=True,
        column_config={
            "title": "Movie",
            "release_year": "Year",
            "budget": st.column_config.NumberColumn(
                "Budget (USD)",
                format="$%d"
            ),
            "revenue": st.column_config.NumberColumn(
                "Revenue (USD)",
                format="$%d"
            ),
            "vote_average": "Rating"
        }
    )

    st.caption(
        "All results reflect the selected filters. "
        "Movies may belong to multiple genres."
    )


# ============================================================
# 9. MOVIE EXPLORER PAGE
# ============================================================

elif page == "Movie Explorer":

    st.title("🔍 Movie Explorer")

    st.write(
        "Search, filter and explore individual movies."
    )

    search = st.text_input(
        "Search by movie title or director",
        placeholder="Avatar, Christopher Nolan..."
    )

    explorer_data = filtered_movies.copy()

    if search:

        title_match = (
            explorer_data["title"]
            .str.contains(
                search,
                case=False,
                regex=False,
                na=False
            )
        )

        director_match = (
            explorer_data["director"]
            .str.contains(
                search,
                case=False,
                regex=False,
                na=False
            )
        )

        explorer_data = explorer_data[
            title_match | director_match
        ]

    col1, col2 = st.columns(2)

    with col1:

        sort_option = st.selectbox(
            "Sort movies by",
            [
                "Revenue",
                "Budget",
                "Rating",
                "Release Year",
                "Popularity",
                "Title"
            ]
        )

    with col2:

        ascending = st.checkbox(
            "Ascending order",
            value=False
        )

    sort_mapping = {
        "Revenue": "revenue",
        "Budget": "budget",
        "Rating": "vote_average",
        "Release Year": "release_year",
        "Popularity": "popularity",
        "Title": "title"
    }

    explorer_data = explorer_data.sort_values(
        sort_mapping[sort_option],
        ascending=ascending,
        na_position="last"
    )

    st.metric(
        "Matching Movies",
        f"{len(explorer_data):,}"
    )

    if explorer_data.empty:

        st.info("No matching movies found.")
        st.stop()

    display_columns = [
        "title",
        "release_year",
        "director",
        "main_genre",
        "runtime",
        "budget",
        "revenue",
        "vote_average",
        "vote_count"
    ]

    st.dataframe(
        explorer_data[display_columns],
        width="stretch",
        hide_index=True,
        height=450
    )

    download_csv(
        explorer_data[display_columns],
        "filtered_movies.csv",
        "movie_download"
    )

    st.divider()

    st.subheader("Individual Movie Details")

    movie_options = dict(
        zip(
            explorer_data["movie_id"],
            explorer_data.apply(
                lambda row:
                    f"{row['title']} "
                    f"({row['release_year']})",
                axis=1
            )
        )
    )

    selected_movie_id = st.selectbox(
        "Select a movie",
        options=list(movie_options.keys()),
        format_func=lambda movie_id:
            movie_options[movie_id]
    )

    movie = explorer_data.loc[
        explorer_data["movie_id"]
        == selected_movie_id
    ].iloc[0]

    st.header(movie["title"])

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Budget",
        format_money(movie["budget"])
    )

    col2.metric(
        "Revenue",
        format_money(movie["revenue"])
    )

    col3.metric(
        "Profit Proxy",
        format_money(movie["profit"])
    )

    col4.metric(
        "Rating",
        f"{movie['vote_average']:.1f}/10"
        if pd.notna(movie["vote_average"])
        else "N/A"
    )

    movie_genre_names = genre_data.loc[
        genre_data["movie_id"] == selected_movie_id,
        "genre_name"
    ].tolist()

    st.write(
        "**Director:**",
        movie["director"]
    )

    st.write(
        "**Cast:**",
        movie["top_cast"]
    )

    st.write(
        "**Genres:**",
        ", ".join(movie_genre_names)
        or "Unknown"
    )

    st.write(
        "**Runtime:**",
        movie["runtime"],
        "minutes"
    )

    st.write(
        "**Production Companies:**",
        movie["company_names"]
    )

    st.write(
        "**Production Countries:**",
        movie["country_names"]
    )

    st.write(
        "**Financial Performance:**",
        movie["financial_performance"]
    )

    if pd.notna(movie["roi"]):

        st.write(
            "**Estimated ROI:**",
            f"{movie['roi']:,.2f}%"
        )


# ============================================================
# 10. GENRE ANALYSIS PAGE
# ============================================================

elif page == "Genre Analysis":

    st.title("🎭 Genre Analysis")

    st.write(
        "Compare movie genres using financial "
        "and audience-related indicators."
    )

    genre_financial = filtered_genre_data[
        filtered_genre_data["has_financial_data"]
        == True
    ].copy()

    if genre_financial.empty:

        st.warning(
            "No complete financial records "
            "for the selected filters."
        )

        st.stop()

    minimum_movies = st.slider(
        "Minimum financial records per genre",
        min_value=1,
        max_value=100,
        value=20
    )

    genre_stats = (
        genre_financial
        .groupby("genre_name")
        .agg(
            movie_count=("movie_id", "count"),
            average_budget=("budget", "mean"),
            average_revenue=("revenue", "mean"),
            median_revenue=("revenue", "median"),
            average_rating=("vote_average", "mean"),
            median_roi=("roi", "median")
        )
        .reset_index()
    )

    genre_stats = genre_stats[
        genre_stats["movie_count"]
        >= minimum_movies
    ].copy()

    if genre_stats.empty:

        st.warning(
            "Reduce the minimum number of records."
        )

        st.stop()

    genre_stats["Average Budget (M USD)"] = (
        genre_stats["average_budget"] / 1_000_000
    )

    genre_stats["Average Revenue (M USD)"] = (
        genre_stats["average_revenue"] / 1_000_000
    )

    genre_stats["Median Revenue (M USD)"] = (
        genre_stats["median_revenue"] / 1_000_000
    )

    best_revenue = genre_stats.loc[
        genre_stats["average_revenue"].idxmax()
    ]

    best_roi = genre_stats.loc[
        genre_stats["median_roi"].idxmax()
    ]

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Genres Compared",
        len(genre_stats)
    )

    col2.metric(
        "Highest Average Revenue",
        best_revenue["genre_name"],
        format_money(
            best_revenue["average_revenue"]
        ),
        delta_color="off"
    )

    col3.metric(
        "Highest Median ROI",
        best_roi["genre_name"],
        f"{best_roi['median_roi']:.1f}%",
        delta_color="off"
    )

    st.divider()

    metric = st.selectbox(
        "Comparison metric",
        [
            "Average Revenue (M USD)",
            "Median Revenue (M USD)",
            "Average Budget (M USD)",
            "median_roi",
            "average_rating",
            "movie_count"
        ]
    )

    plot_data = genre_stats.sort_values(
        metric,
        ascending=False
    )

    fig = px.bar(
        plot_data,
        x=metric,
        y="genre_name",
        orientation="h",
        color=metric,
        color_continuous_scale="Viridis",
        title=f"Genre Comparison: {metric}",
        labels={
            "genre_name": "Genre",
            "median_roi": "Median ROI (%)",
            "average_rating": "Average Rating",
            "movie_count": "Movie Count"
        }
    )

    fig.update_layout(
        yaxis=dict(autorange="reversed"),
        height=650
    )

    display_chart(fig)

    left, right = st.columns(2)

    with left:

        comparison = genre_stats.melt(
            id_vars="genre_name",
            value_vars=[
                "Average Budget (M USD)",
                "Average Revenue (M USD)"
            ],
            var_name="Metric",
            value_name="Amount"
        )

        fig = px.bar(
            comparison,
            x="Amount",
            y="genre_name",
            color="Metric",
            barmode="group",
            orientation="h",
            title="Average Budget vs. Revenue",
            labels={
                "genre_name": "Genre",
                "Amount": "Million USD"
            },
            color_discrete_sequence=COLORS
        )

        fig.update_layout(height=650)

        display_chart(fig)

    with right:

        boxplot_data = genre_financial[
            genre_financial["genre_name"].isin(
                genre_stats["genre_name"]
            )
        ].copy()

        boxplot_data["Log Revenue"] = np.log1p(
            boxplot_data["revenue"].astype(float)
        )

        fig = px.box(
            boxplot_data,
            x="Log Revenue",
            y="genre_name",
            title="Revenue Distribution by Genre",
            labels={"genre_name": "Genre"},
            color_discrete_sequence=COLORS
        )

        fig.update_layout(height=650)

        display_chart(fig)

    st.subheader("Genre Statistics")

    st.dataframe(
        genre_stats.round(2),
        width="stretch",
        hide_index=True
    )

    download_csv(
        genre_stats,
        "genre_statistics.csv",
        "genre_download"
    )

    st.info(
        "A movie can belong to multiple genres. "
        "Genre groups are therefore not mutually exclusive."
    )


# ============================================================
# 11. FINANCIAL ANALYSIS PAGE
# ============================================================

elif page == "Financial Analysis":

    st.title("💰 Financial Analysis")

    st.write(
        "Investigate relationships between "
        "movie budgets, revenue and estimated returns."
    )

    financial = filtered_financial.copy()

    if financial.empty:

        st.warning(
            "No complete financial records "
            "match the selected filters."
        )

        st.stop()

    financial["revenue_above_budget"] = (
        financial["revenue"]
        > financial["budget"]
    ).astype(int)

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Revenue",
        format_money(
            financial["revenue"].sum()
        )
    )

    col2.metric(
        "Total Budget",
        format_money(
            financial["budget"].sum()
        )
    )

    col3.metric(
        "Median Estimated ROI",
        f"{financial['roi'].median():.1f}%"
    )

    col4.metric(
        "Revenue Above Budget",
        f"{financial['revenue_above_budget'].mean() * 100:.1f}%"
    )

    st.divider()

    log_scale = st.checkbox(
        "Use logarithmic scales",
        value=False
    )

    fig = px.scatter(
        financial,
        x="budget_millions",
        y="revenue_millions",
        color="financial_performance",
        hover_name="title",
        hover_data=[
            "release_year",
            "vote_average"
        ],
        log_x=log_scale,
        log_y=log_scale,
        opacity=0.6,
        title="Movie Budget vs. Revenue",
        labels={
            "budget_millions": "Budget (Million USD)",
            "revenue_millions": "Revenue (Million USD)",
            "financial_performance": "Performance"
        },
        color_discrete_sequence=COLORS
    )

    display_chart(fig)

    financial["budget_category"] = pd.cut(
        financial["budget"].astype(float),
        bins=[
            0,
            10_000_000,
            50_000_000,
            100_000_000,
            np.inf
        ],
        labels=[
            "Low Budget",
            "Medium Budget",
            "High Budget",
            "Blockbuster Budget"
        ],
        right=False
    )

    budget_stats = (
        financial
        .groupby(
            "budget_category",
            observed=True
        )
        .agg(
            movie_count=("movie_id", "count"),
            average_budget=("budget", "mean"),
            average_revenue=("revenue", "mean"),
            median_roi=("roi", "median"),
            success_rate=("revenue_above_budget", "mean")
        )
        .reset_index()
    )

    budget_stats["success_rate"] *= 100

    budget_stats["Average Budget (M USD)"] = (
        budget_stats["average_budget"] / 1_000_000
    )

    budget_stats["Average Revenue (M USD)"] = (
        budget_stats["average_revenue"] / 1_000_000
    )

    left, right = st.columns(2)

    with left:

        comparison = budget_stats.melt(
            id_vars="budget_category",
            value_vars=[
                "Average Budget (M USD)",
                "Average Revenue (M USD)"
            ],
            var_name="Metric",
            value_name="Amount"
        )

        fig = px.bar(
            comparison,
            x="budget_category",
            y="Amount",
            color="Metric",
            barmode="group",
            title="Budget Category Comparison",
            labels={
                "budget_category": "Budget Category",
                "Amount": "Million USD"
            },
            color_discrete_sequence=COLORS
        )

        display_chart(fig)

    with right:

        fig = px.bar(
            budget_stats,
            x="budget_category",
            y="success_rate",
            color="success_rate",
            title="Revenue Above Budget Rate",
            labels={
                "budget_category": "Budget Category",
                "success_rate": "Percentage (%)"
            },
            color_continuous_scale="Teal"
        )

        fig.update_yaxes(range=[0, 100])

        display_chart(fig)

    st.subheader("Historical Financial Trends")

    annual_stats = (
        financial
        .dropna(subset=["release_year"])
        .groupby("release_year")
        .agg(
            movie_count=("movie_id", "count"),
            average_budget=("budget", "mean"),
            average_revenue=("revenue", "mean")
        )
        .reset_index()
    )

    annual_stats = annual_stats[
        annual_stats["movie_count"] >= 10
    ].copy()

    annual_stats["Average Budget"] = (
        annual_stats["average_budget"] / 1_000_000
    )

    annual_stats["Average Revenue"] = (
        annual_stats["average_revenue"] / 1_000_000
    )

    fig = px.line(
        annual_stats,
        x="release_year",
        y=[
            "Average Budget",
            "Average Revenue"
        ],
        markers=True,
        labels={
            "release_year": "Release Year",
            "value": "Million USD",
            "variable": "Metric"
        },
        color_discrete_sequence=COLORS
    )

    display_chart(fig)

    st.subheader("Correlation Analysis")

    correlation_columns = [
        "budget",
        "revenue",
        "runtime",
        "vote_average",
        "popularity",
        "vote_count",
        "genre_count"
    ]

    correlation_method = st.radio(
        "Correlation method",
        ["Pearson", "Spearman"],
        horizontal=True
    )

    correlation = financial[
        correlation_columns
    ].corr(
        method=correlation_method.lower()
    )

    fig = px.imshow(
        correlation,
        text_auto=".2f",
        color_continuous_scale="RdBu_r",
        zmin=-1,
        zmax=1,
        title=f"{correlation_method} Correlation Matrix"
    )

    display_chart(fig)

    st.warning(
        "Revenue minus budget is only a profit proxy. "
        "Marketing, distribution and other expenses "
        "are not included. Correlation does not imply causation."
    )


# ============================================================
# 12. REVENUE PREDICTION PAGE
# ============================================================

elif page == "Revenue Prediction":

    st.title("🤖 Movie Revenue Prediction")

    st.write(
        "Enter hypothetical movie characteristics "
        "to estimate its box office revenue."
    )

    try:

        model, feature_columns, metadata = load_model(
            MODELS_PATH / "revenue_model.pkl",
            MODELS_PATH / "feature_columns.pkl",
            MODELS_PATH / "model_metadata.json"
        )

    except Exception as error:

        st.error(
            "Trained model files are unavailable. "
            "Complete 05_machine_learning.ipynb first."
        )

        st.code(str(error))
        st.stop()

    trained_version = metadata.get(
        "library_versions", {}
    ).get("scikit_learn")

    if trained_version != sklearn.__version__:

        st.warning(
            f"Model was trained with scikit-learn "
            f"{trained_version}. Current version: "
            f"{sklearn.__version__}."
        )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Selected Model",
        metadata["selected_model"]
    )

    col2.metric(
        "Test MAE",
        format_money(
            metadata["test_metrics"]["MAE"]
        )
    )

    col3.metric(
        "Test R²",
        f"{metadata['test_metrics']['R2']:.3f}"
    )

    st.divider()

    st.subheader("Movie Characteristics")

    ranges = metadata["training_feature_ranges"]

    genre_mapping = {
        genre: (
            "genre_"
            + genre.lower().replace(" ", "_")
        )
        for genre in genre_names
    }

    available_genres = [
        genre
        for genre in genre_names
        if genre_mapping[genre] in metadata.get("supported_genres", feature_columns)
    ]

    with st.form("prediction_form"):

        left, right = st.columns(2)

        with left:

            budget = st.number_input(
                "Production Budget (USD)",
                min_value=int(ranges["budget"]["min"]),
                max_value=int(ranges["budget"]["max"]),
                value=50_000_000,
                step=1_000_000
            )

            runtime = st.number_input(
                "Runtime (Minutes)",
                min_value=1,
                max_value=500,
                value=120,
                step=5
            )

        with right:

            release_year = st.number_input(
                "Release Year",
                min_value=int(ranges["release_year"]["min"]),
                max_value=int(ranges["release_year"]["max"]),
                value=int(ranges["release_year"]["max"]),
                step=1
            )

            months = [
                "January",
                "February",
                "March",
                "April",
                "May",
                "June",
                "July",
                "August",
                "September",
                "October",
                "November",
                "December"
            ]

            release_month = st.selectbox(
                "Release Month",
                months,
                index=6
            )

        prediction_genres = st.multiselect(
            "Select Movie Genres",
            available_genres,
            default=[
                genre
                for genre in ["Action", "Adventure"]
                if genre in available_genres
            ]
        )

        submitted = st.form_submit_button(
            "Predict Movie Revenue",
            type="primary",
            width="stretch"
        )

    if submitted:

        input_data = pd.DataFrame(
            0,
            index=[0],
            columns=feature_columns
        )

        input_data["budget"] = budget
        input_data["runtime"] = runtime
        input_data["release_year"] = release_year

        input_data["release_month"] = (
            months.index(release_month) + 1
        )

        input_data["genre_count"] = len(
            prediction_genres
        )

        for genre in prediction_genres:

            feature_name = genre_mapping[genre]

            input_data[feature_name] = 1

        input_data = input_data[feature_columns]

        outside_ranges = []

        for feature in [
            "budget",
            "runtime",
            "release_year",
            "release_month"
        ]:

            value = input_data[feature].iloc[0]

            if (
                value < ranges[feature]["min"]
                or value > ranges[feature]["max"]
            ):

                outside_ranges.append(feature)

        if outside_ranges:

            st.warning(
                "Some inputs are outside the training range: "
                + ", ".join(outside_ranges)
                + ". Predictions may be unreliable."
            )

        if not prediction_genres:

            st.warning(
                "No genres were selected. "
                "The model will treat genre indicators as zero."
            )

        predicted_revenue = float(
            model.predict(input_data)[0]
        )

        st.info(f"Held-out mean absolute error: {format_money(metadata['test_metrics']['MAE'])}. This is a rough estimate, not a prediction interval or guaranteed revenue.")

        if predicted_revenue < 0:

            st.error(
                "The model returned an invalid negative "
                "revenue estimate. Try different inputs."
            )

        else:

            estimated_profit = (
                predicted_revenue - budget
            )

            estimated_roi = (
                estimated_profit / budget * 100
            )

            st.success(
                "Prediction completed successfully."
            )

            st.subheader("Prediction Results")

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Predicted Revenue",
                format_money(predicted_revenue)
            )

            col2.metric(
                "Estimated Profit Proxy",
                format_money(estimated_profit)
            )

            col3.metric(
                "Estimated ROI",
                f"{estimated_roi:,.2f}%"
            )

            comparison = pd.DataFrame({
                "Category": [
                    "Production Budget",
                    "Predicted Revenue"
                ],
                "Amount": [
                    budget / 1_000_000,
                    predicted_revenue / 1_000_000
                ]
            })

            fig = px.bar(
                comparison,
                x="Category",
                y="Amount",
                color="Category",
                title="Budget vs. Predicted Revenue",
                labels={
                    "Amount": "Million USD"
                },
                color_discrete_sequence=COLORS
            )

            fig.update_layout(
                showlegend=False
            )

            display_chart(fig)

            prediction_export = pd.DataFrame({
                "Budget": [budget],
                "Runtime": [runtime],
                "Release Year": [release_year],
                "Release Month": [release_month],
                "Genres": [
                    ", ".join(prediction_genres)
                ],
                "Model": [
                    metadata["selected_model"]
                ],
                "Predicted Revenue": [
                    predicted_revenue
                ],
                "Estimated Profit Proxy": [
                    estimated_profit
                ],
                "Estimated ROI (%)": [
                    estimated_roi
                ]
            })

            download_csv(
                prediction_export,
                "movie_revenue_prediction.csv",
                "prediction_download"
            )

        st.divider()

        st.subheader("Model Input Features")

        st.dataframe(
            input_data,
            width="stretch",
            hide_index=True
        )

    with st.expander("Model Information and Limitations"):

        st.write(
            "**Training records:**",
            metadata["training_records"]
        )

        st.write(
            "**Testing records:**",
            metadata["testing_records"]
        )

        st.write(
            "**Number of features:**",
            metadata["number_of_features"]
        )

        st.write(
            "**Model selection criterion:**",
            metadata["selection_metric"]
        )

        st.write(
            "**Training release-year range:**",
            int(ranges["release_year"]["min"]),
            "to",
            int(ranges["release_year"]["max"])
        )

        st.write(
            "The model uses budget, runtime, release date "
            "features and encoded genres."
        )

        st.write(
            "Post-release popularity and audience ratings "
            "are excluded to reduce data leakage."
        )

        st.warning(
            "This model was trained on historical movies. "
            "Its accuracy on contemporary or future movies "
            "has not been established. Predictions are "
            "estimates, not guaranteed financial outcomes."
        )


# ============================================================
# 13. MODEL EVALUATION PAGE
# ============================================================

elif page == "Model Evaluation":

    st.title("📊 Machine Learning Evaluation")

    st.write(
        "Compare regression models, evaluate predictive "
        "performance and examine prediction errors."
    )

    try:

        model_results = read_result(
            "model_comparison.csv"
        )

        cv_results = read_result(
            "cross_validation_results.csv"
        )

        selection_results = read_result(
            "model_selection_results.csv"
        )

        prediction_results = read_result(
            "prediction_results.csv"
        )

        permutation_table = read_result(
            "permutation_importance.csv"
        )

        overfitting_results = read_result(
            "overfitting_analysis.csv"
        )

    except Exception as error:

        st.error(
            "Machine learning results are unavailable. "
            "Complete the machine learning notebook first."
        )

        st.code(str(error))
        st.stop()

    selected_name = (
        selection_results
        .sort_values("CV RMSE Mean")
        .iloc[0]["Model"]
    )

    selected_model = model_results.loc[
        model_results["Model"] == selected_name
    ].iloc[0]

    st.success(
        f"Selected model: {selected_name}. "
        "Selection was based on training "
        "cross-validation RMSE."
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Test MAE",
        format_money(selected_model["MAE"])
    )

    col2.metric(
        "Test RMSE",
        format_money(selected_model["RMSE"])
    )

    col3.metric(
        "Test R²",
        f"{selected_model['R2']:.4f}"
    )

    col4.metric(
        "RMSE Improvement",
        f"{selected_model['RMSE Improvement (%)']:.2f}%"
    )

    st.divider()

    st.subheader("Model Performance Comparison")

    comparison = model_results.copy()

    comparison["MAE (M USD)"] = (
        comparison["MAE"] / 1_000_000
    )

    comparison["RMSE (M USD)"] = (
        comparison["RMSE"] / 1_000_000
    )

    st.dataframe(
        comparison[
            [
                "Model",
                "MAE (M USD)",
                "RMSE (M USD)",
                "R2",
                "RMSE Improvement (%)",
                "Selected by CV"
            ]
        ].round(4),
        width="stretch",
        hide_index=True
    )

    left, right = st.columns(2)

    with left:

        fig = px.bar(
            comparison,
            x="Model",
            y="RMSE (M USD)",
            color="Model",
            title="Test RMSE Comparison",
            color_discrete_sequence=COLORS
        )

        fig.update_layout(
            showlegend=False
        )

        display_chart(fig)

    with right:

        fig = px.bar(
            comparison,
            x="Model",
            y="R2",
            color="Model",
            title="Test R-Squared Comparison",
            color_discrete_sequence=COLORS
        )

        fig.update_layout(
            showlegend=False
        )

        display_chart(fig)

    st.subheader("Cross-Validation Results")

    cv_plot = cv_results.copy()

    cv_plot["RMSE (M USD)"] = (
        cv_plot["CV RMSE Mean"] / 1_000_000
    )

    cv_plot["RMSE Std (M USD)"] = (
        cv_plot["CV RMSE Std"] / 1_000_000
    )

    fig = px.bar(
        cv_plot,
        x="Model",
        y="RMSE (M USD)",
        error_y="RMSE Std (M USD)",
        color="Model",
        title="5-Fold Cross-Validation",
        color_discrete_sequence=COLORS
    )

    fig.update_layout(
        showlegend=False
    )

    display_chart(fig)

    st.subheader("Actual vs. Predicted Revenue")

    prediction_results["Actual (M USD)"] = (
        prediction_results["Actual Revenue"]
        / 1_000_000
    )

    prediction_results["Predicted (M USD)"] = (
        prediction_results["Predicted Revenue"]
        / 1_000_000
    )

    fig = px.scatter(
        prediction_results,
        x="Actual (M USD)",
        y="Predicted (M USD)",
        hover_name="title",
        opacity=0.6,
        color_discrete_sequence=COLORS
    )

    min_value = min(
        prediction_results["Actual (M USD)"].min(),
        prediction_results["Predicted (M USD)"].min()
    )

    max_value = max(
        prediction_results["Actual (M USD)"].max(),
        prediction_results["Predicted (M USD)"].max()
    )

    fig.add_trace(
        go.Scatter(
            x=[min_value, max_value],
            y=[min_value, max_value],
            mode="lines",
            name="Perfect Prediction",
            line=dict(
                color="red",
                dash="dash"
            )
        )
    )

    display_chart(fig)

    left, right = st.columns(2)

    with left:

        prediction_results["Residual (M USD)"] = (
            prediction_results["Residual"]
            / 1_000_000
        )

        fig = px.histogram(
            prediction_results,
            x="Residual (M USD)",
            nbins=40,
            title="Residual Distribution",
            color_discrete_sequence=COLORS
        )

        fig.add_vline(
            x=0,
            line_dash="dash",
            line_color="red"
        )

        display_chart(fig)

    with right:

        fig = px.scatter(
            prediction_results,
            x="Predicted (M USD)",
            y="Residual (M USD)",
            hover_name="title",
            title="Residual Plot",
            color_discrete_sequence=COLORS
        )

        fig.add_hline(
            y=0,
            line_dash="dash",
            line_color="red"
        )

        display_chart(fig)

    st.subheader("Feature Importance")

    importance = (
        permutation_table
        .nlargest(15, "Importance Mean")
        .copy()
    )

    importance["Importance (M USD)"] = (
        importance["Importance Mean"]
        / 1_000_000
    )

    importance["Std (M USD)"] = (
        importance["Importance Std"]
        / 1_000_000
    )

    fig = px.bar(
        importance,
        x="Importance (M USD)",
        y="Feature",
        error_x="Std (M USD)",
        orientation="h",
        title="Permutation Feature Importance",
        color_discrete_sequence=COLORS
    )

    fig.update_layout(
        yaxis=dict(autorange="reversed")
    )

    display_chart(fig)

    st.caption(
        "Permutation importance measures the change "
        "in predictive performance after shuffling "
        "a feature. It does not establish causation."
    )

    st.subheader("Overfitting Analysis")

    overfitting_plot = overfitting_results.melt(
        id_vars="Model",
        value_vars=[
            "Training R2",
            "Testing R2"
        ],
        var_name="Dataset",
        value_name="R2"
    )

    fig = px.bar(
        overfitting_plot,
        x="Model",
        y="R2",
        color="Dataset",
        barmode="group",
        title="Training vs. Testing Performance",
        color_discrete_sequence=COLORS
    )

    display_chart(fig)

    st.subheader("Largest Prediction Errors")

    st.dataframe(
        prediction_results.nlargest(
            15,
            "Absolute Error"
        )[
            [
                "title",
                "Actual Revenue",
                "Predicted Revenue",
                "Absolute Error"
            ]
        ],
        width="stretch",
        hide_index=True
    )

    download_csv(
        model_results,
        "model_comparison.csv",
        "model_download"
    )

    with st.expander("Understanding the Evaluation Metrics"):

        st.markdown("""
        **MAE — Mean Absolute Error**

        The average absolute difference between
        actual and predicted revenue.
        Lower values indicate better performance.

        **RMSE — Root Mean Squared Error**

        A prediction error metric that penalizes
        large errors more strongly than MAE.
        Lower values are better.

        **R² — Coefficient of Determination**

        Measures predictive performance relative
        to predicting the mean of the evaluated targets.
        Higher values are generally better.
        Negative values are possible.

        **Baseline Model**

        The Dummy Regressor predicts the mean
        revenue of the training dataset.

        **Cross-Validation**

        The training dataset is divided into five
        folds to evaluate model performance.

        The final test dataset is not used
        for hyperparameter tuning or model selection.
        """)


# ============================================================
# 14. FOOTER
# ============================================================

st.divider()

st.caption(
    "TMDB Movie Analytics | "
    "Introduction to Data Mining and Storage | "
    "Final Academic Project"
)

st.caption(
    "Data source: "
    "https://www.kaggle.com/datasets/tmdb/tmdb-movie-metadata"
)
