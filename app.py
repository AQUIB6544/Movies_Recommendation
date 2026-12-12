import requests
import streamlit as st

# ==============================================================================
# CONFIGURATION
# ==============================================================================
API_BASE = "https://movies-recommendation-qbfv.onrender.com/docs" or "http://127.0.0.1:8000"
TMDB_IMG = "https://image.tmdb.org/t/p/w500"

st.set_page_config(
    page_title="Movie Recommender",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ==============================================================================
# MODERN CINEMATIC DARK UI (CSS) - NO EMOJIS, HUMAN-DESIGNED AESTHETIC
# ==============================================================================
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

/* Global Reset & Base Styling */
html, body, [data-testid="stAppViewContainer"] {
    font-family: 'Inter', -apple-system, sans-serif;
    background-color: #0B0F19 !important;
    color: #F3F4F6 !important;
}

.block-container {
    padding-top: 1.8rem !important;
    padding-bottom: 3rem !important;
    max-width: 1380px !important;
}

/* Sidebar Styling */
[data-testid="stSidebar"] {
    background-color: #0D1321 !important;
    border-right: 1px solid rgba(255, 255, 255, 0.05) !important;
}

.sidebar-section-title {
    font-size: 0.78rem;
    font-weight: 600;
    color: #9CA3AF;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    margin-top: 1.2rem;
    margin-bottom: 0.8rem;
}

/* Navigation Active Button Style */
.nav-button-active {
    background-color: #1E293B !important;
    border: 1px solid #38BDF8 !important;
    color: #FFFFFF !important;
}

/* App Header & Titles */
.app-header {
    font-size: 2.1rem;
    font-weight: 700;
    letter-spacing: -0.02em;
    color: #FFFFFF;
    margin-bottom: 0.2rem;
}

.app-subtitle {
    color: #9CA3AF;
    font-size: 0.92rem;
    margin-bottom: 1.5rem;
    font-weight: 400;
}

.section-title {
    font-size: 1.4rem;
    font-weight: 600;
    color: #FFFFFF;
    margin-top: 1.6rem;
    margin-bottom: 1rem;
    letter-spacing: -0.01em;
}

/* Search Box Styling */
div[data-testid="stTextInput"] input {
    background-color: #121926 !important;
    border: 1px solid rgba(255, 255, 255, 0.08) !important;
    color: #F3F4F6 !important;
    border-radius: 8px !important;
    padding: 0.7rem 1rem !important;
    font-size: 0.95rem !important;
}
div[data-testid="stTextInput"] input:focus {
    border-color: #38BDF8 !important;
    box-shadow: 0 0 0 1px #38BDF8 !important;
}

/* Movie Card Components */
.movie-card-poster {
    border-radius: 10px;
    overflow: hidden;
    aspect-ratio: 2 / 3;
    object-fit: cover;
    margin-bottom: 0.5rem;
}

.movie-card-title {
    font-size: 0.92rem;
    font-weight: 600;
    line-height: 1.25rem;
    color: #FFFFFF;
    height: 2.5rem;
    overflow: hidden;
    margin-top: 0.4rem;
    margin-bottom: 0.2rem;
}

.movie-card-meta {
    font-size: 0.8rem;
    color: #9CA3AF;
    margin-bottom: 0.55rem;
}

.rating-badge {
    color: #F59E0B;
    font-weight: 600;
}

.genre-tag {
    display: inline-block;
    padding: 0.25rem 0.65rem;
    margin-right: 0.4rem;
    margin-bottom: 0.4rem;
    border-radius: 6px;
    font-size: 0.78rem;
    font-weight: 500;
    background-color: #162032;
    border: 1px solid rgba(255, 255, 255, 0.06);
    color: #E2E8F0;
}

.poster-placeholder {
    aspect-ratio: 2 / 3;
    display: flex;
    align-items: center;
    justify-content: center;
    border: 1px dashed rgba(255, 255, 255, 0.1);
    border-radius: 10px;
    color: #6B7280;
    font-size: 0.85rem;
    background-color: #111827;
}

/* Custom Styled Buttons */
div.stButton > button {
    border-radius: 6px !important;
    font-size: 0.85rem !important;
    font-weight: 500 !important;
    background-color: #121926 !important;
    border: 1px solid rgba(255, 255, 255, 0.1) !important;
    color: #E2E8F0 !important;
    transition: all 0.2s ease !important;
}
div.stButton > button:hover {
    background-color: #1E293B !important;
    border-color: #38BDF8 !important;
    color: #FFFFFF !important;
}

hr {
    border-color: rgba(255, 255, 255, 0.06) !important;
    margin: 1.5rem 0 !important;
}
</style>
""",
    unsafe_allow_html=True,
)

# ==============================================================================
# STATE & ROUTING
# ==============================================================================
if "view" not in st.session_state:
    st.session_state.view = "home"  # home | details
if "selected_tmdb_id" not in st.session_state:
    st.session_state.selected_tmdb_id = None

qp_view = st.query_params.get("view")
qp_id = st.query_params.get("id")
if qp_view in ("home", "details"):
    st.session_state.view = qp_view
if qp_id:
    try:
        st.session_state.selected_tmdb_id = int(qp_id)
        st.session_state.view = "details"
    except ValueError:
        pass


def goto_home():
    st.session_state.view = "home"
    st.query_params["view"] = "home"
    if "id" in st.query_params:
        del st.query_params["id"]
    st.rerun()


def goto_details(tmdb_id: int):
    st.session_state.view = "details"
    st.session_state.selected_tmdb_id = int(tmdb_id)
    st.query_params["view"] = "details"
    st.query_params["id"] = str(int(tmdb_id))
    st.rerun()


# ==============================================================================
# API HELPERS
# ==============================================================================
@st.cache_data(ttl=60)
def api_get_json(path: str, params: dict | None = None):
    try:
        r = requests.get(f"{API_BASE}{path}", params=params, timeout=20)
        if r.status_code >= 400:
            return None, f"Server returned HTTP {r.status_code}"
        return r.json(), None
    except Exception as e:
        return None, f"Could not connect to backend ({e})"


def poster_grid(cards, cols=6, key_prefix="grid"):
    if not cards:
        st.info("No movies found matching your criteria.")
        return

    rows = (len(cards) + cols - 1) // cols
    idx = 0
    for r in range(rows):
        colset = st.columns(cols, gap="medium")
        for c in range(cols):
            if idx >= len(cards):
                break
            m = cards[idx]
            idx += 1

            tmdb_id = m.get("tmdb_id")
            title = m.get("title", "Untitled")
            poster = m.get("poster_url")
            year = (m.get("release_date") or "")[:4]
            rating = m.get("vote_average")

            meta_parts = []
            if year:
                meta_parts.append(year)
            if rating is not None and float(rating) > 0:
                meta_parts.append(f"Rating: {float(rating):.1f}")
            meta_text = " | ".join(meta_parts) if meta_parts else "Details"

            with colset[c]:
                if poster:
                    st.image(poster, use_column_width=True)
                else:
                    st.markdown(
                        "<div class='poster-placeholder'>No Poster</div>",
                        unsafe_allow_html=True,
                    )

                st.markdown(
                    f"<div class='movie-card-title'>{title}</div>"
                    f"<div class='movie-card-meta'>{meta_text}</div>",
                    unsafe_allow_html=True,
                )

                if st.button(
                    "View Details",
                    key=f"{key_prefix}_{r}_{c}_{idx}_{tmdb_id}",
                    use_container_width=True,
                ):
                    if tmdb_id:
                        goto_details(tmdb_id)


def to_cards_from_tfidf_items(tfidf_items):
    cards = []
    for x in tfidf_items or []:
        tmdb = x.get("tmdb") or {}
        if tmdb.get("tmdb_id"):
            cards.append(
                {
                    "tmdb_id": tmdb["tmdb_id"],
                    "title": tmdb.get("title") or x.get("title") or "Untitled",
                    "poster_url": tmdb.get("poster_url"),
                    "release_date": tmdb.get("release_date"),
                    "vote_average": tmdb.get("vote_average"),
                }
            )
    return cards


def parse_tmdb_search_to_cards(data, keyword: str, limit: int = 24):
    keyword_l = keyword.strip().lower()
    raw_items = []

    if isinstance(data, dict) and "results" in data:
        for m in data.get("results") or []:
            title = (m.get("title") or "").strip()
            tmdb_id = m.get("id")
            if not title or not tmdb_id:
                continue
            poster_path = m.get("poster_path")
            raw_items.append(
                {
                    "tmdb_id": int(tmdb_id),
                    "title": title,
                    "poster_url": f"{TMDB_IMG}{poster_path}" if poster_path else None,
                    "release_date": m.get("release_date", ""),
                    "vote_average": m.get("vote_average"),
                }
            )
    elif isinstance(data, list):
        for m in data:
            tmdb_id = m.get("tmdb_id") or m.get("id")
            title = (m.get("title") or "").strip()
            if not title or not tmdb_id:
                continue
            raw_items.append(
                {
                    "tmdb_id": int(tmdb_id),
                    "title": title,
                    "poster_url": m.get("poster_url"),
                    "release_date": m.get("release_date", ""),
                    "vote_average": m.get("vote_average"),
                }
            )
    else:
        return [], []

    matched = [x for x in raw_items if keyword_l in x["title"].lower()]
    final_list = matched if matched else raw_items

    suggestions = []
    for x in final_list[:10]:
        year = (x.get("release_date") or "")[:4]
        label = f"{x['title']} ({year})" if year else x["title"]
        suggestions.append((label, x["tmdb_id"]))

    return suggestions, final_list[:limit]


# ==============================================================================
# SIDEBAR
# ==============================================================================
with st.sidebar:
    st.markdown("<div class='sidebar-section-title'>Navigation</div>", unsafe_allow_html=True)
    if st.button("Discover Movies", use_container_width=True):
        goto_home()

    st.markdown("---")
    st.markdown("<div class='sidebar-section-title'>Feed Settings</div>", unsafe_allow_html=True)

    category_map = {
        "Popular": "popular",
        "Trending": "trending",
        "Top Rated": "top_rated",
        "Now Playing": "now_playing",
        "Upcoming": "upcoming",
    }
    selected_cat_label = st.selectbox("Category", list(category_map.keys()), index=0)
    home_category = category_map[selected_cat_label]

    min_rating = st.slider("Minimum Rating", 0.0, 9.0, 0.0, 0.5)
    sort_by = st.selectbox("Sort By", ["Default", "Highest Rated", "Newest First"])
    grid_cols = st.slider("Columns per Row", 4, 8, 6)


# ==============================================================================
# MAIN CONTAINER HEADER
# ==============================================================================
st.markdown("<div class='app-header'>Movie Recommender</div>", unsafe_allow_html=True)
st.markdown(
    "<div class='app-subtitle'>Search titles, explore trending films, and get content-based recommendations.</div>",
    unsafe_allow_html=True,
)
st.divider()


# ==============================================================================
# VIEW 1: HOME (DISCOVER)
# ==============================================================================
if st.session_state.view == "home":
    typed = st.text_input(
        "Search Movies",
        placeholder="Enter a movie title (e.g. Inception, Batman, Toy Story)...",
        label_visibility="collapsed",
    )

    if typed.strip():
        if len(typed.strip()) < 2:
            st.caption("Type at least 2 characters to search.")
        else:
            data, err = api_get_json("/tmdb/search", params={"query": typed.strip()})
            if err or data is None:
                st.error(err)
            else:
                suggestions, cards = parse_tmdb_search_to_cards(
                    data, typed.strip(), limit=24
                )

                if suggestions:
                    labels = ["Select a quick match..."] + [s[0] for s in suggestions]
                    selected = st.selectbox(
                        "Quick Jump", labels, index=0, label_visibility="collapsed"
                    )
                    if selected != "Select a quick match...":
                        label_to_id = {s[0]: s[1] for s in suggestions}
                        goto_details(label_to_id[selected])

                st.markdown(f"<div class='section-title'>Search Results for '{typed.strip()}'</div>", unsafe_allow_html=True)
                poster_grid(cards, cols=grid_cols, key_prefix="search_results")
        st.stop()

    # Home Feed View
    st.markdown(f"<div class='section-title'>{selected_cat_label} Movies</div>", unsafe_allow_html=True)

    home_cards, err = api_get_json(
        "/home", params={"category": home_category, "limit": 24}
    )
    if err or not home_cards:
        st.error(err or "Failed to load movies from server.")
        st.stop()

    # Filtering & Sorting logic
    filtered_cards = [
        m for m in home_cards if (m.get("vote_average") or 0) >= min_rating
    ]
    if sort_by == "Highest Rated":
        filtered_cards.sort(key=lambda x: x.get("vote_average") or 0, reverse=True)
    elif sort_by == "Newest First":
        filtered_cards.sort(key=lambda x: x.get("release_date") or "", reverse=True)

    poster_grid(filtered_cards, cols=grid_cols, key_prefix="home_feed")


# ==============================================================================
# VIEW 2: MOVIE DETAILS & RECOMMENDATIONS
# ==============================================================================
elif st.session_state.view == "details":
    tmdb_id = st.session_state.selected_tmdb_id
    if not tmdb_id:
        st.warning("No movie selected.")
        if st.button("Back to Discover"):
            goto_home()
        st.stop()

    if st.button("Back to Discover"):
        goto_home()

    data, err = api_get_json(f"/movie/id/{tmdb_id}")
    if err or not data:
        st.error(err or "Could not load movie details.")
        st.stop()

    st.write("")
    left, right = st.columns([1, 2.5], gap="large")

    with left:
        if data.get("poster_url"):
            st.image(data["poster_url"], use_column_width=True)
        else:
            st.markdown(
                "<div class='poster-placeholder'>No Poster Available</div>",
                unsafe_allow_html=True,
            )

    with right:
        st.markdown(f"<h1 style='margin-top: 0; margin-bottom: 0.3rem; font-size: 2.2rem; font-weight: 700; color: #FFFFFF;'>{data.get('title', 'Untitled')}</h1>", unsafe_allow_html=True)

        release = data.get("release_date") or "Unknown"
        st.markdown(f"<div style='color: #9CA3AF; font-size: 0.9rem; margin-bottom: 0.8rem;'>Release Date: {release}</div>", unsafe_allow_html=True)

        genres = data.get("genres", [])
        if genres:
            tags_html = "".join(
                f"<span class='genre-tag'>{g['name']}</span>" for g in genres
            )
            st.markdown(tags_html, unsafe_allow_html=True)

        st.markdown("<div style='margin-top: 1.5rem; font-weight: 600; font-size: 1.05rem; color: #FFFFFF; margin-bottom: 0.5rem;'>Overview</div>", unsafe_allow_html=True)
        st.write(data.get("overview") or "No overview available for this title.")

    st.divider()
    st.markdown("<div class='section-title'>Recommendations</div>", unsafe_allow_html=True)

    title = (data.get("title") or "").strip()
    if title:
        bundle, err2 = api_get_json(
            "/movie/search",
            params={"query": title, "tfidf_top_n": 12, "genre_limit": 12},
        )

        if not err2 and bundle:
            tab1, tab2 = st.tabs(["Content-Based (TF-IDF)", "Same Genre"])

            with tab1:
                tfidf_cards = to_cards_from_tfidf_items(
                    bundle.get("tfidf_recommendations")
                )
                poster_grid(tfidf_cards, cols=grid_cols, key_prefix="details_tfidf")

            with tab2:
                genre_cards = bundle.get("genre_recommendations", [])
                poster_grid(genre_cards, cols=grid_cols, key_prefix="details_genre")
        else:
            genre_only, err3 = api_get_json(
                "/recommend/genre", params={"tmdb_id": tmdb_id, "limit": 18}
            )
            if not err3 and genre_only:
                poster_grid(
                    genre_only, cols=grid_cols, key_prefix="details_genre_fallback"
                )
            else:
                st.info("No recommendations available for this movie right now.")
    else:
        st.info("No title available to compute recommendations.")
