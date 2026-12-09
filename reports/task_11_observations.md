# Task 11 - Streamlit UI Development & Model Integration

## Objective

Build the user-facing application for the TED Talks Recommendation System. This task integrates the completed backend models - Content-Based (Task 6), Collaborative Filtering (Task 8) and Hybrid (Task 9) - into a single Streamlit interface, handles invalid inputs gracefully, and serves both cold-start and personalised recommendation modes with clear metadata and scoring.

## Setup / Inputs

| Item | Value |
|---|---|
| Entry point | `app.py` |
| Framework | Streamlit (tested on 1.68.0; `requirements.txt` pins `streamlit>=1.36`) |
| Talks catalogue | `data/processed/ted_talks_cleaned.csv` - 4,005 × 16 |
| CB artefacts | `tfidf_matrix_exp3.npz` (4,005 × 23,643), `cosine_sim_exp3.npy` (4,005 × 4,005), `tfidf_vectorizer_exp3.joblib` |
| CF bundle | `cf_model.joblib` - `user_item` (500 × 200), `user_means` (500,), `sim_df` (500 × 500), `k = 20` |
| Interactions | `data/interaction/user_interactions.csv` - 9,778 ratings (90.22% sparse) |
| CF universe | 500 simulated users × 200 interacted talks |
| Caching | `@st.cache_data` for talks + talk-id index; `@st.cache_resource` for CB and CF models |
| Modes | 4, selected from the sidebar |

Large artefacts are loaded once per session and reused, so inference during interaction is a cheap array lookup rather than a rebuild.

## What was done

1. Added cached loaders in `src/loaders.py` for the catalogue, CB artefacts, CF bundle and the `talk_id -> row index` map.
2. Built the four sidebar modes and wired each to the existing model functions without altering their logic.
3. **Home:** landing page reporting dataset metrics (4,005 talks, 23,643 TF-IDF terms, 500 CF users, 200 CF talks) and the architecture.
4. **Content-based:** fuzzy title resolution (`difflib`) against the Exp3 TF-IDF matrix, cosine ranking, self-exclusion, and top-N card display.
5. **Hybrid:** user selection, seed talk, an α slider, and three side-by-side result tabs.
6. **Personalized:** a 10-talk rating onboarding flow that builds a TF-IDF profile and returns CB-only recommendations.
7. Applied a premium, minimalist UI (custom cards, hero, sidebar, buttons) via injected CSS without touching any model call or data path.
8. Hardened error, empty and loading states, including a safe fallback when the pickled CF artefact cannot be unpickled.

## Application Architecture

`app.py` is split into four modes accessible from the sidebar. The UI only orchestrates inputs, caching and rendering; the recommendation logic stays in `src/`.

| Mode | Sidebar label | Purpose |
|---|---|---|
| 1 | 🏠 Home | Landing page with dataset metrics and architecture summary |
| 2 | 🔍 Content-based (seed talk) | Cold-start recommendations from a seed title |
| 3 | 🤝 Hybrid (existing user) | CB / CF / Hybrid lists for a simulated user and α slider |
| 4 | 👤 Personalized (rate-10) | Onboarding profile from 10 ratings -> CB recommendations |

### Mode 1 - 🏠 Home
Introduces the system and shows the headline metrics. It explains the three models and notes the Task 10 result that pure Content-Based (α = 1.0) wins at 90% sparsity.

### Mode 2 - 🔍 Content-based (seed talk)
Designed for the cold-start problem. A typed title is resolved with exact then partial matching, falling back to `difflib` fuzzy matching, and scored with cosine similarity over the Task 6 Exp3 matrix (Title + Description + Tags). The seed talk is excluded and the top-N most similar talks are rendered as cards with CB scores.

### Mode 3 - 🤝 Hybrid (existing user)
Allows users to test the full Task 6 + Task 8 integration. Users select one of the 500 simulated users, enter a seed talk and adjust the **α slider** (0.0–1.0). The app renders three lists in `st.tabs`: **Content (CB)**, **Collaborative (CF)** and **Hybrid**. The hybrid score uses the confidence-weighted formula from Task 9:

```
hybrid = α · CB_norm + (1 − α) · CF_norm · CF_conf,   CF_conf = min(n_raters / 5, 1)
```

Rated talks are removed before normalisation and duplicates are merged, so each talk receives a single combined score.

### Mode 4 - 👤 Personalized (rate-10)
A cold-start onboarding flow for users who are not in the simulated dataset. Users are shown 10 random TED Talks and rate them on a 1–5 scale, with a **🔄 Regenerate talks** button to draw a new set. On submit, the app builds a TF-IDF profile by averaging the vectors of talks rated ≥ 4 (falling back to the top-rated talk), L2-normalises it, and scores the whole catalogue to produce CB-only recommendations, excluding already-rated talks.

**Justification:** Task 10 showed that at 90% sparsity pure Content-Based (α = 1.0) outperforms CF and the Hybrid model, so the profile-based CB approach is the most accurate choice for cold-start users.

## UI/UX Design & Error Handling

The interface was iteratively polished into a premium, minimalist (ChatGPT/Apple-style) aesthetic using only native Streamlit components plus custom CSS injected via `st.markdown(<style>...</style>, unsafe_allow_html=True)`.

- **Typography & spacing:** system-ui font stack, wider main-content padding, lighter headings with more space below, and generous spacing between cards.
- **Cards:** borderless `.ted-card` with a soft drop shadow, a faded rank badge, a larger bold title, lighter speaker/occupation text, a ~250-character truncated description, minimalist tag pills, a score block, and a rounded-pill "Open on TED" link.
- **Home:** a subtle gradient hero and four floating stat tiles that share the card shadow system.
- **Sidebar:** tinted background, extra top/left padding, spaced radio rows with a subtle hover/active background highlight, and the "Built with…" footer pinned to the bottom; the default red radio dot is removed.
- **Buttons:** rounded-pill appearance with a subtle lift/shadow hover.
- **Dark mode:** no hardcoded text colours; surfaces use `var(--secondary-background-color)` with neutral rgba fallbacks so both light and dark themes read correctly.
- **Chrome:** the default hamburger menu, footer, deploy button and status widget are hidden for a production feel.

**Error handling**

- Unknown seed titles return a fuzzy-matched suggestion instead of crashing.
- Unknown `user_id` inputs, or users with no CF-usable history, fall back to the popularity list (`suggest_cold_start`, top 10 by views).
- `cf_model.joblib` loading is wrapped in `try/except`; if a pandas version mismatch prevents unpickling, the model is transparently rebuilt from `user_interactions.csv`.
- Empty states (no seed entered, no results) display helpful `st.info`/`st.error` messages rather than blank screens.
- Model calls run inside `st.spinner` so long operations are clearly indicated.

## Verification & Testing

The application was tested end-to-end using Streamlit's native `AppTest` framework and manual interaction.

| Check | Result |
|---|---|
| Import / startup | All artefacts load without exceptions |
| Home | Hero + 4 stat tiles render with correct metrics |
| Content-based (idle) | Empty-state info message shown |
| Content-based (seed) | 5 ranked cards returned; scores formatted (CB `:.4f`) |
| Hybrid (seed) | 3 tabs rendered; CB, CF and Hybrid cards; no exceptions |
| Personalized onboarding | 10 ratings saved in `st.session_state`; ranked recommendations generated |
| Invalid input | Suggestion / fallback message, no crash |
| Empty search | Helpful info message, no crash |

`AppTest` exercised Home, Content-based (idle + seed), Hybrid (idle + seed) and the full Personalized submit flow with **zero exceptions**.

## Observations

- **Caching keeps inference instant.** The TF-IDF matrix, cosine matrix and CF bundle load once per session, so switching modes or re-querying is an array lookup.
- **Cold-start is covered two ways.** Content-based mode needs only a seed title, while Personalized mode bootstraps a profile from a handful of ratings.
- **The UI follows Task 10's evidence.** Personalized serves CB-only because pure CB won at 90% sparsity, rather than forcing a hybrid.
- **Degradation is graceful.** Version-mismatched artefacts and unknown users are rebuilt or replaced by fallbacks instead of surfacing errors.
- **The premium polish is purely cosmetic.** CSS and card rendering changes do not touch data paths, cache decorators, ranking logic or model calls.

## Limitations

- **Simulated users only.** Hybrid mode relies on the 500 Task 7 users; there is no authentication or persistent user store.
- **Session-local ratings.** Personalized ratings live in `st.session_state` and reset when the session ends.
- **Single-seed CB.** Content-based mode ranks from one seed talk; it does not build a multi-talk profile (Personalized does).
- **Version-pinned artefact.** `cf_model.joblib` may fail to unpickle across pandas versions; the app rebuilds it from CSV, which adds cost on first load.
- **No diversity/popularity re-ranking.** Results follow the underlying scores only.
- **Conservative fuzzy matching.** `difflib` may return no suggestion for heavily misspelled titles.

## Deliverables produced

| File | Role |
|---|---|
| `app.py` | Main Streamlit application (4 modes, caching, UI orchestration) |
| `src/loaders.py` | Cached artefact loading (talks, CB, CF, talk-id index) |
| `src/cb.py` | Content-based logic + profile building for Personalized mode |
| `src/cf.py` | Mean-centred user-based CF |
| `src/hybrid.py` | Confidence-weighted hybrid fusion |
| `src/ui.py` | Premium card rendering (`talk_card`) and cold-start fallback |
| `requirements.txt` | Adds `streamlit>=1.36` |
| Screenshots | Home, Content-based, Hybrid, Personalized onboarding |

Run the app with:

```bash
.venv\Scripts\python.exe -m streamlit run app.py
```

## Next steps

- Task 12: end-to-end deployment testing, finalising the root `README.md`, and deploying the app to Streamlit Community Cloud.
- Optional: add diversity re-ranking (MMR), popularity re-ranking with log-transformed views, and persistent user profiles.
