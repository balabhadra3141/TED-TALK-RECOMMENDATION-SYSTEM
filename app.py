"""TED Talks Recommender - Task 11 Streamlit UI."""
import streamlit as st
import pandas as pd

# Notice ensure_artifacts is now imported
from src.loaders import (
    ensure_artifacts, 
    load_talks, 
    load_cb, 
    load_cf, 
    load_tid_to_idx
)
from src.cb import (
    recommend_cb,
    build_profile_vector_from_ratings,
    recommend_from_profile,
    sample_random_talks,
)
from src.cf import recommend_cf
from src.hybrid import recommend_hybrid
from src.ui import talk_card, suggest_cold_start

st.set_page_config(page_title="TED Talks Recommender", page_icon="🎙️",
                   layout="wide")

# ---- Premium / minimalist styling (native Streamlit + injected CSS) ----
st.markdown(
    """
    <style>
      /* ---------- Typography & spacing ---------- */
      html, body, .stApp, .stMarkdown, p, label, button, input, textarea,
      select, h1, h2, h3, h4, h5, h6 {
          font-family: system-ui, -apple-system, BlinkMacSystemFont,
                       "Segoe UI", Roboto, Helvetica, Arial, sans-serif
                       !important;
      }
      .block-container {
          padding-top: 3.5rem !important;
          padding-bottom: 5rem !important;
          padding-left: 3rem !important;
          padding-right: 3rem !important;
          max-width: 1120px !important;
          margin-left: auto !important;
          margin-right: auto !important;
      }
      h1 { font-weight: 600 !important; letter-spacing: -0.03em !important;
           margin-bottom: 1.1rem !important; }
      h2, h3 { font-weight: 600 !important; letter-spacing: -0.02em !important;
               margin-bottom: 0.85rem !important; }

      /* ---------- Hide default Streamlit chrome ---------- */
      #MainMenu { visibility: hidden; }
      footer { visibility: hidden; }
      [data-testid="stDecoration"] { display: none; }
      [data-testid="stStatusWidget"] { visibility: hidden; }
      [data-testid="stAppDeployButton"] { display: none; }
      header[data-testid="stHeader"] { background: transparent; }

      /* ---------- Sidebar ---------- */
      section[data-testid="stSidebar"] {
          background: var(--secondary-background-color,
                          rgba(120,120,120,0.04));
          border-right: 1px solid rgba(128,128,128,0.12);
          --primary-color: #8a94a6;
      }
      [data-testid="stSidebarUserContent"] {
          display: flex;
          flex-direction: column;
          min-height: 100%;
          padding: 2.5rem 1.6rem 1.4rem 1.6rem;
      }
      [data-testid="stSidebarUserContent"] > div {
          display: flex;
          flex-direction: column;
          flex: 1 1 auto;
      }
      section[data-testid="stSidebar"] h1 {
          font-size: 1.12rem !important;
          font-weight: 600 !important;
          letter-spacing: -0.01em !important;
          margin-bottom: 1.6rem !important;
      }
      section[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {
          font-size: 0.72rem;
          text-transform: uppercase;
          letter-spacing: 0.08em;
          opacity: 0.5;
      }

      /* Radio: spacious rows, subtle hover/active, no red dot */
      [data-testid="stSidebar"] [data-testid="stRadio"]
          [role="radiogroup"] {
          display: flex;
          flex-direction: column;
          gap: 6px;
      }
      [data-testid="stSidebar"] [data-testid="stRadio"]
          [role="radiogroup"] label {
          padding: 9px 12px !important;
          border-radius: 11px;
          cursor: pointer;
          width: 100%;
          transition: background 0.16s ease;
      }
      [data-testid="stSidebar"] [data-testid="stRadio"]
          [role="radiogroup"] label:hover {
          background: rgba(128,128,128,0.10);
      }
      [data-testid="stSidebar"] [data-testid="stRadio"]
          [role="radiogroup"] label:has(input:checked) {
          background: rgba(128,128,128,0.16);
      }
      [data-testid="stSidebar"] [data-testid="stRadio"]
          [role="radiogroup"] label:has(input:checked) p {
          font-weight: 650;
      }
      /* hide the default radio circle, keep the label text */
      [data-testid="stSidebar"] [data-testid="stRadio"]
          [role="radiogroup"] label >
          div:not([data-testid="stMarkdownContainer"]):not(
          :has([data-testid="stMarkdownContainer"])) {
          display: none !important;
      }

      /* Sidebar footer pinned to the bottom */
      [data-testid="stSidebarUserContent"] > div > div:has(.sidebar-footer),
      [data-testid="stSidebarUserContent"]
          div[data-testid="stElementContainer"]:has(.sidebar-footer) {
          margin-top: auto;
      }
      .sidebar-footer {
          margin-top: auto;
          padding-top: 14px;
          border-top: 1px solid rgba(128,128,128,0.15);
          font-size: 0.73rem;
          line-height: 1.5;
          opacity: 0.55;
      }

      /* ---------- Buttons: rounded pill + soft hover ---------- */
      .stButton button,
      [data-testid="stFormSubmitButton"] button {
          border-radius: 999px !important;
          padding: 0.52rem 1.2rem !important;
          font-weight: 600 !important;
          border: 1px solid rgba(128,128,128,0.22) !important;
          box-shadow: 0 1px 2px rgba(0,0,0,0.04);
          transition: transform 0.12s ease, box-shadow 0.12s ease,
                      background 0.12s ease;
      }
      .stButton button:hover,
      [data-testid="stFormSubmitButton"] button:hover {
          transform: translateY(-1px);
          box-shadow: 0 6px 16px rgba(0,0,0,0.10);
      }

      /* ---------- Home hero banner ---------- */
      .ted-hero {
          padding: 44px 40px;
          border-radius: 26px;
          background: linear-gradient(135deg,
              rgba(99,102,241,0.12),
              rgba(56,189,248,0.07) 55%,
              rgba(99,102,241,0.015));
          box-shadow: 0 10px 40px rgba(0,0,0,0.045);
          margin-bottom: 26px;
      }
      .ted-hero-title {
          font-size: 2.05rem;
          font-weight: 600;
          letter-spacing: -0.03em;
          line-height: 1.18;
      }
      .ted-hero-tagline {
          margin-top: 10px;
          font-size: 1rem;
          line-height: 1.5;
          opacity: 0.72;
          max-width: 680px;
      }

      /* ---------- Home stat tiles (floating, borderless) ---------- */
      .ted-stat {
          padding: 20px 22px;
          min-height: 88px;
          border-radius: 18px;
          background: var(--secondary-background-color,
                          rgba(120,120,120,0.06));
          box-shadow: 0 4px 16px rgba(0,0,0,0.05);
          transition: transform 0.16s ease, box-shadow 0.16s ease;
      }
      .ted-stat:hover {
          transform: translateY(-2px);
          box-shadow: 0 10px 26px rgba(0,0,0,0.08);
      }
      .ted-stat-value {
          font-size: 1.7rem;
          font-weight: 700;
          line-height: 1.2;
          letter-spacing: -0.02em;
      }
      .ted-stat-label { font-size: 0.8rem; opacity: 0.6; margin-top: 4px; }

      /* ---------- Recommendation cards (soft, borderless) ---------- */
      .ted-card {
          display: flex;
          gap: 24px;
          align-items: flex-start;
          justify-content: space-between;
          padding: 24px;
          border-radius: 18px;
          background: var(--secondary-background-color,
                          rgba(120,120,120,0.06));
          box-shadow: 0 4px 16px rgba(0,0,0,0.05);
          margin-bottom: 16px;
          transition: transform 0.18s ease, box-shadow 0.18s ease;
      }
      .ted-card:hover {
          transform: translateY(-2px);
          box-shadow: 0 12px 30px rgba(0,0,0,0.08);
      }
      .ted-card-main { flex: 1 1 auto; min-width: 0; }
      .ted-card-title {
          font-size: 1.18rem;
          font-weight: 700;
          line-height: 1.3;
          letter-spacing: -0.015em;
          margin-bottom: 6px;
      }
      .ted-rank { opacity: 0.4; font-weight: 600; margin-right: 8px; }
      .ted-card-meta {
          font-size: 0.82rem;
          opacity: 0.58;
          margin-bottom: 10px;
      }
      .ted-card-desc {
          font-size: 0.92rem;
          line-height: 1.55;
          opacity: 0.8;
          margin-bottom: 13px;
      }
      .ted-pills { display: flex; flex-wrap: wrap; gap: 6px; }
      .ted-pill {
          background: rgba(120,120,120,0.13);
          color: inherit;
          border-radius: 999px;
          padding: 2px 9px;
          font-size: 0.72rem;
          line-height: 1.5;
          opacity: 0.9;
      }
      .ted-card-side {
          flex: 0 0 auto;
          display: flex;
          flex-direction: column;
          align-items: flex-end;
          gap: 8px;
          min-width: 110px;
          text-align: right;
      }
      .ted-score-label {
          font-size: 0.66rem;
          text-transform: uppercase;
          letter-spacing: 0.06em;
          opacity: 0.55;
      }
      .ted-score-value { font-size: 1.15rem; font-weight: 700; line-height: 1.2; }
      .ted-nraters { font-size: 0.7rem; opacity: 0.5; }
      .ted-link {
          margin-top: 6px;
          display: inline-block;
          padding: 7px 14px;
          border-radius: 999px;
          font-size: 0.8rem;
          font-weight: 600;
          text-decoration: none;
          color: inherit;
          background: rgba(120,120,120,0.12);
          white-space: nowrap;
          transition: background 0.15s ease, transform 0.15s ease;
      }
      .ted-link:hover {
          background: rgba(120,120,120,0.20);
          transform: translateY(-1px);
      }

      /* ---------- Forms: soften the default box ---------- */
      [data-testid="stForm"] {
          border-radius: 18px !important;
          border: 1px solid rgba(128,128,128,0.14) !important;
          padding: 8px 4px !important;
      }

      /* ---------- Responsive ---------- */
      @media (max-width: 640px) {
          .block-container {
              padding-left: 1.2rem !important;
              padding-right: 1.2rem !important;
          }
          .ted-card { flex-direction: column; }
          .ted-card-side {
              align-items: flex-start;
              text-align: left;
              width: 100%;
          }
      }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---- Ensure data exists (downloads from HF if missing), then load ----
ensure_artifacts()

talks = load_talks()
vec, tfidf, cos, df_cb = load_cb()
cf_model = load_cf()
tid_to_idx = load_tid_to_idx()


def _add_rank(df: pd.DataFrame) -> pd.DataFrame:
    """Ensure a 'Rank' column starts at 1, regardless of source df."""
    df = df.reset_index(drop=True).copy()
    df.insert(0, "Rank", range(1, len(df) + 1))
    return df


def _short(text: str, limit: int = 70) -> str:
    """Collapse whitespace and trim long user input for messages."""
    text = " ".join(str(text).split())
    return text if len(text) <= limit else text[:limit].rstrip() + "…"


def _stat_card(col, label: str, value: str) -> None:
    """Floating, borderless stat tile used on the Home screen."""
    col.markdown(
        f"<div class='ted-stat'>"
        f"<div class='ted-stat-value'>{value}</div>"
        f"<div class='ted-stat-label'>{label}</div>"
        f"</div>",
        unsafe_allow_html=True,
    )


# ---- Sidebar ----
st.sidebar.title("🎙️ TED Talks Recommender")
mode = st.sidebar.radio(
    "Mode",
    [
        "🏠 Home",
        "🔍 Content-based (seed talk)",
        "🤝 Hybrid (existing user)",
        "👤 Personalized (rate-10)",
    ],
)
st.sidebar.markdown(
    "<div class='sidebar-footer'>Built with TF-IDF · User-CF · Hybrid fusion"
    "</div>",
    unsafe_allow_html=True,
)

# =========================================================
# HOME
# =========================================================
if mode.startswith("🏠"):
    st.markdown(
        f"""
        <div class="ted-hero">
          <div class="ted-hero-title">🎙️ TED Talks Recommendation System</div>
          <div class="ted-hero-tagline">
            Find your next great idea - content-based, collaborative,
            and hybrid recommendations across {len(talks):,} talks.
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2, c3, c4 = st.columns(4)
    _stat_card(c1, "Talks", f"{len(talks):,}")
    _stat_card(c2, "TF-IDF terms", f"{tfidf.shape[1]:,}")
    _stat_card(c3, "CF users", f"{cf_model['user_item'].shape[0]}")
    _stat_card(c4, "CF talks", f"{cf_model['user_item'].shape[1]}")

    st.subheader("How it works")
    st.markdown(
        """
- **Content-Based (Exp3)** - TF-IDF on *title + description + tags*, cosine similarity.
- **Collaborative Filtering** - mean-centered user-based CF (k = 20 neighbours).
- **Hybrid** - confidence-weighted blend of both:
  `α·CB + (1−α)·CF·min(n_raters/5, 1)`.
"""
    )
    st.info(
        "Task 10 evaluation showed pure CB wins at 90% sparsity - "
        "the Personalized tab therefore builds your profile from "
        "ratings and serves CB-ranked recommendations directly. "
        "The Hybrid tab lets you experiment with the full blend."
    )

# =========================================================
# CONTENT-BASED
# =========================================================
elif mode.startswith("🔍"):
    st.title("🔍 Content-based recommendations")
    st.caption("Pick any of the 4,005 talks - no user history required.")

    seed = st.text_input(
        "Search a TED talk by title",
        placeholder="e.g. averting the climate crisis",
    )
    top_n = st.slider("Number of recommendations", 1, 20, 5)

    if seed.strip():
        with st.spinner("Finding similar talks..."):
            resolved, recs, suggestion = recommend_cb(seed.strip(), df_cb, cos, top_n)

        if recs is None:
            st.error(f"Talk not found: {_short(seed)!r}.")
            if suggestion:
                st.info(f"Did you mean **{suggestion}**?")
        else:
            st.success(f"Seed: **{resolved}**")
            recs = _add_rank(recs)
            for _, row in recs.iterrows():
                talk_card(row, talks, show_cb=True)
    else:
        st.info("Type a talk title above to get started.")

# =========================================================
# HYBRID (EXISTING USER)
# =========================================================
elif mode.startswith("🤝"):
    st.title("🤝 Hybrid recommendations (existing user)")
    st.caption(
        "Pick one of the 500 simulated users, a seed talk, and blend "
        "Content-Based and Collaborative signals with an α slider."
    )

    users = cf_model["user_item"].index.tolist()
    user_id = st.selectbox(
        "Choose a user",
        users,
        index=users.index("U0001") if "U0001" in users else 0,
    )
    seed = st.text_input(
        "Seed talk (what are you in the mood for?)",
        placeholder="e.g. do schools kill creativity",
    )
    alpha = st.slider(
        "Hybrid α  (0 = pure CF, 1 = pure CB)", 0.0, 1.0, 0.5, 0.05
    )
    top_n = st.slider("Number of recommendations", 1, 20, 5)

    if not seed.strip():
        st.info("Enter a seed talk to start.")
    else:
        with st.spinner("Scoring CB, CF, and Hybrid..."):
            cb, cf, hy, err = recommend_hybrid(
                user_id, seed.strip(), alpha, talks, cos, cf_model, top_n=top_n
            )

        if err:
            st.error(err)
            if "Unknown" in err or "no CF" in err:
                st.warning("Showing popularity fallback instead:")
                for _, r in suggest_cold_start(talks).iterrows():
                    talk_card(r, talks)
        else:
            tab_cb, tab_cf, tab_hy = st.tabs(
                ["Content (CB)", "Collaborative (CF)", "Hybrid"]
            )
            with tab_cb:
                cb = _add_rank(cb.head(top_n))
                for _, r in cb.iterrows():
                    talk_card(r, talks, show_cb=True)
            with tab_cf:
                cf = _add_rank(cf.head(top_n))
                for _, r in cf.iterrows():
                    talk_card(r, talks, show_cf=True)
            with tab_hy:
                for _, r in hy.iterrows():   # hybrid already has Rank from src
                    talk_card(r, talks, show_hybrid=True)

# =========================================================
# PERSONALIZED (RATE-10 ONBOARDING → CB-ONLY)
# =========================================================
else:
    st.title("👤 Personalized recommendations")

    # ---- Session state init ----
    if "onboard_talks" not in st.session_state:
        st.session_state.onboard_talks = sample_random_talks(talks, n=10)
    if "user_ratings" not in st.session_state:
        st.session_state.user_ratings = {}

    # ---- PHASE 1: Onboarding (compulsory) ----
    if not st.session_state.user_ratings:
        st.subheader("Rate a few talks so we can learn your taste")
        st.caption(
            "No history needed - rate what you've seen. "
            "We'll build your profile from talks you rated 4 or 5."
        )

        # Regenerate random talks
        if st.button("🔄 Regenerate talks"):
            st.session_state.onboard_talks = sample_random_talks(talks, n=10)
            for _, row in st.session_state.onboard_talks.iterrows():
                st.session_state.pop(f"rating_{row['talk_id']}", None)
            st.rerun()

        st.divider()

        with st.form("onboarding_form"):
            n_talks = len(st.session_state.onboard_talks)
            for i, (_, row) in enumerate(
                st.session_state.onboard_talks.iterrows()
            ):
                st.markdown(f"**{row['title']}**")
                st.slider(
                    label=f"Rate this talk ({row['talk_id']})",
                    min_value=1, max_value=5, value=3,
                    key=f"rating_{row['talk_id']}",
                    label_visibility="collapsed",
                )
                if i < n_talks - 1:
                    st.divider()

            submitted = st.form_submit_button(
                "Get my recommendations", use_container_width=True
            )

        if submitted:
            st.session_state.user_ratings = {
                int(row["talk_id"]): int(
                    st.session_state[f"rating_{row['talk_id']}"]
                )
                for _, row in st.session_state.onboard_talks.iterrows()
            }
            st.rerun()

        st.stop()  # nothing below runs until ratings are submitted

    # ---- PHASE 2: Recommendations from ratings ----
    st.success(f"You've rated {len(st.session_state.user_ratings)} talks.")

    with st.expander("Adjust my ratings"):
        for tid, r in list(st.session_state.user_ratings.items()):
            title = talks.loc[talks["talk_id"] == tid, "title"].iloc[0]
            new_r = st.slider(
                f"**{title}**",
                min_value=1, max_value=5, value=r,
                key=f"adjust_{tid}",
            )
            st.session_state.user_ratings[tid] = new_r

        if st.button("Clear ratings & re-onboard"):
            st.session_state.user_ratings = {}
            st.session_state.onboard_talks = sample_random_talks(talks, n=10)
            st.rerun()

    # ---- Build profile + recommend ----
    profile = build_profile_vector_from_ratings(
        st.session_state.user_ratings, tfidf, tid_to_idx
    )

    top_n = st.slider("Number of recommendations", 1, 20, 10)

    if profile is None:
        st.error(
            "Could not build a profile from your ratings. "
            "Rate at least one talk 4 or 5."
        )
    else:
        with st.spinner("Ranking talks for your profile..."):
            recs = recommend_from_profile(
                profile, talks, tfidf, top_n=top_n,
                exclude_tids=set(st.session_state.user_ratings.keys()),
            )
        if recs is None or recs.empty:
            st.warning("No recommendations found.")
        else:
            st.subheader(f"Top {top_n} recommended talks for you")
            recs = _add_rank(recs)
            for _, row in recs.iterrows():
                talk_card(row, talks, show_cb=True)