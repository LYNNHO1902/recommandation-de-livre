
import streamlit as st

from recommender import BookRecommender
from explainability import generate_explanation


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="BookMind | Book Discovery",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# --------------------------------------------------
# STYLE
# --------------------------------------------------

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@500;600;700&display=swap');

    .stApp {
        background-color: #F7F5F0;
        color: #202A36;
        font-family: 'DM Sans', sans-serif;
    }

    .block-container {
        max-width: 1180px;
        padding-top: 2rem;
        padding-bottom: 4rem;
    }

    h1, h2, h3 {
        font-family: 'Playfair Display', serif !important;
        color: #17283D !important;
    }

    .brand {
        font-family: 'Playfair Display', serif;
        font-size: 30px;
        font-weight: 700;
        color: #17283D;
    }

    .tagline {
        color: #78818C;
        font-size: 13px;
        letter-spacing: 2px;
        text-transform: uppercase;
    }

    .hero {
        background: #17283D;
        color: white;
        padding: 38px;
        border-radius: 18px;
        margin-top: 25px;
        margin-bottom: 30px;
    }

    .hero h1 {
        color: white !important;
        font-size: 39px;
        margin-bottom: 10px;
    }

    .hero p {
        color: #D1D8E0;
        font-size: 16px;
    }

    .metric {
        background: white;
        padding: 18px;
        border: 1px solid #E8E4DC;
        border-radius: 12px;
        text-align: center;
    }

    .metric-value {
        color: #17283D;
        font-size: 25px;
        font-weight: 700;
    }

    .metric-label {
        color: #7B8490;
        font-size: 12px;
    }

    .book-card {
        background: white;
        padding: 22px;
        border: 1px solid #EAE6DF;
        border-radius: 14px;
        min-height: 190px;
        margin-bottom: 12px;
    }

    .book-author {
        color: #7B8490;
        font-size: 13px;
        margin-top: 4px;
    }

    .book-summary {
        color: #525D69;
        font-size: 13px;
        line-height: 1.6;
        margin-top: 12px;
    }

    .score {
        color: #A77B42;
        font-size: 14px;
        font-weight: 700;
    }

    .genre {
        display: inline-block;
        background: #F0EDE6;
        color: #596575;
        padding: 4px 9px;
        border-radius: 20px;
        font-size: 11px;
        margin: 3px 3px 3px 0;
    }

    .section-label {
        color: #A77B42;
        font-size: 12px;
        letter-spacing: 2px;
        font-weight: 700;
        text-transform: uppercase;
    }

    div[data-testid="stButton"] button {
        border-radius: 9px;
    }

    [data-testid="stMetric"] {
        background: white;
        padding: 15px;
        border-radius: 12px;
        border: 1px solid #EAE6DF;
    }
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# CHARGEMENT DU MOTEUR
# --------------------------------------------------

@st.cache_resource
def load_recommender():
    return BookRecommender()


try:
    engine = load_recommender()
except Exception as error:
    st.error(f"Impossible de charger le moteur : {error}")
    st.stop()


# --------------------------------------------------
# HEADER
# --------------------------------------------------

col_brand, col_info = st.columns([3, 1])

with col_brand:
    st.markdown(
        '<div class="brand">BookMind 📚</div>'
        '<div class="tagline">Discover your next story</div>',
        unsafe_allow_html=True
    )

with col_info:
    st.caption("AI-powered book discovery")


# --------------------------------------------------
# HERO
# --------------------------------------------------

st.markdown("""
<div class="hero">
    <div class="section-label">Your next chapter starts here</div>
    <h1>Find your next favorite book.</h1>
    <p>
        Explore stories connected by their themes, characters
        and narratives. Discover books beyond the obvious.
    </p>
</div>
""", unsafe_allow_html=True)


# --------------------------------------------------
# STATISTIQUES
# --------------------------------------------------

total_books = len(engine.books)

m1, m2, m3 = st.columns(3)

m1.metric("Books in catalogue", f"{total_books:,}".replace(",", " "))
m2.metric("AI clusters", "30")
m3.metric("Recommendation engine", "TF-IDF + Cosine")


st.divider()


# --------------------------------------------------
# RECHERCHE
# --------------------------------------------------

st.markdown(
    '<div class="section-label">01 — Book discovery</div>',
    unsafe_allow_html=True
)

st.header("Which book did you enjoy?")

query = st.text_input(
    "Search by title or author",
    placeholder="Example: Dracula, George Orwell, Harry Potter..."
)

if query.strip():

    search_results = engine.search_books(query, limit=30)

    if search_results.empty:
        st.warning("No books found. Try another title or author.")

    else:

        st.success(f"{len(search_results)} matching books found.")

        selected_id = st.selectbox(
            "Select a book",
            options=search_results["book_id"].tolist(),
            format_func=lambda book_id: (
                lambda row: f"{row['title']} — {row['author']}"
            )(
                search_results[
                    search_results["book_id"] == book_id
                ].iloc[0]
            )
        )

        selected_book = engine.books[
            engine.books["book_id"] == selected_id
        ].iloc[0]

        st.markdown("---")

        left, right = st.columns([2, 1])

        with left:
            st.subheader(selected_book["title"])
            st.caption(f"By {selected_book['author']}")

            genres = selected_book["genre_list"]

            if genres:
                st.markdown(
                    " ".join(
                        f'<span class="genre">{genre}</span>'
                        for genre in genres[:8]
                    ),
                    unsafe_allow_html=True
                )

            with st.expander("Read the plot summary"):
                st.write(selected_book["summary_clean"])

        with right:
            st.markdown("#### Selected book")
            st.markdown(
                "**Catalogue ID:** "
                + str(selected_book["book_id"])
            )
            st.markdown(
                "**Cluster:** "
                + str(selected_book["cluster_kmeans"])
            )

        st.divider()

        # --------------------------------------------------
        # RECOMMENDATIONS
        # --------------------------------------------------

        st.markdown(
            '<div class="section-label">02 — AI recommendations</div>',
            unsafe_allow_html=True
        )

        st.header("Books you might enjoy")

        with st.spinner("Finding similar stories..."):
            results = engine.recommend(
                selected_id,
                top_n=10
            )

        st.caption(
            f"10 recommendations from a catalogue of "
            f"{total_books:,} books."
        )

        for index, row in results.iterrows():

            st.markdown(
                f"""
                <div class="book-card">
                    <div class="score">
                        {row['similarity_percent']}% text similarity
                    </div>
                    <h3>{row['title']}</h3>
                    <div class="book-author">
                        By {row['author']}
                    </div>
                    <div class="book-summary">
                        {str(row['summary_clean'])[:450]}...
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

            genres = row["genre_list"]

            if genres:
                st.caption("Genres: " + " · ".join(genres[:5]))

            # --------------------------------------------------
            # XAI
            # --------------------------------------------------

            with st.expander("Why is this book recommended?"):

                terms = engine.explain(
                    source_id=selected_id,
                    target_id=row["book_id"],
                    top_terms=8
                )

                explanation = generate_explanation(
                    source_title=selected_book["title"],
                    recommended_title=row["title"],
                    terms=terms
                )

                st.write(explanation)

                if terms:
                    st.markdown("**Shared textual features**")

                    st.markdown(
                        " ".join(
                            f'<span class="genre">{term}</span>'
                            for term in terms
                        ),
                        unsafe_allow_html=True
                    )

                st.caption(
                    "Explanation based on shared TF-IDF features. "
                    "Similarity is not a probability of appreciation."
                )

            st.markdown("")

else:
    st.info(
        "Start by entering a book title or an author's name "
        "in the search field."
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.markdown(
    """
    <div style="text-align:center; color:#87909A; padding:20px;">
        BookMind · Intelligent Book Discovery<br>
        <small>Content-based recommendation · TF-IDF · XAI</small>
    </div>
    """,
    unsafe_allow_html=True
)
