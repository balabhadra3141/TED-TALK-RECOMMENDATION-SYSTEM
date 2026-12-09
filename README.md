<h1 align="center">🎯 TED Talks Recommender</h1>

<p align="center">
  <a href="https://python.org"><img src="https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white" alt="Python"></a>
  <a href="https://jupyter.org"><img src="https://img.shields.io/badge/Jupyter-Notebook-F37626?logo=jupyter&logoColor=white" alt="Jupyter"></a>
  <a href="https://scikit-learn.org"><img src="https://img.shields.io/badge/scikit--learn-1.5+-F7931E?logo=scikit-learn&logoColor=white" alt="scikit-learn"></a>
  <a href="https://pandas.pydata.org"><img src="https://img.shields.io/badge/Pandas-2.2+-150458?logo=pandas&logoColor=white" alt="Pandas"></a>
  <a href="https://numpy.org"><img src="https://img.shields.io/badge/NumPy-1.26+-013243?logo=numpy&logoColor=white" alt="NumPy"></a>
  <a href="https://streamlit.io"><img src="https://img.shields.io/badge/Streamlit-1.36+-FF4B4B?logo=streamlit&logoColor=white" alt="Streamlit"></a>
  <a href="https://ted-talks-recommendation.streamlit.app/"><img src="https://img.shields.io/badge/Live%20Demo-Streamlit-FF4B4B?logo=streamlit&logoColor=white" alt="Live Demo"></a>
  <a href="#"><img src="https://img.shields.io/badge/Status-Complete-brightgreen" alt="Status: Complete"></a>
  <a href="#"><img src="https://img.shields.io/badge/PRs-Welcome-brightgreen.svg" alt="PRs Welcome"></a>
</p>

> **An end-to-end TED Talks recommendation system** - content-based, collaborative, and hybrid engines trained on **4,005 talks**, served through a premium four-mode Streamlit application.

---

## 🌟 Overview

This project processes **4,005 TED Talks** and recommends what to watch next using three complementary engines:

- **Content-Based (TF-IDF Exp3)** - cosine similarity over *title + description + tags* (23,643 terms), chosen by a four-way feature experiment.
- **Collaborative Filtering (User-Based, Mean-Centered)** - predicts ratings from the 500 simulated users' rating patterns with `k = 20` neighbours.
- **Hybrid (Confidence-Weighted)** - blends both signals with `α · CB + (1 − α) · CF · min(n_raters / 5, 1)`.

The final deliverable is a **Streamlit app with 4 modes** - Home, Content-Based, Hybrid, and Personalized (rate-10 onboarding) - **live on [Streamlit Community Cloud](https://ted-talks-recommendation.streamlit.app/)**. Large artefacts are hosted on **Hugging Face Datasets** and fetched on demand, so the app runs without keeping 600 MB+ of data in the GitHub repository.

> 🚀 **Try it live:** [ted-talks-recommendation.streamlit.app](https://ted-talks-recommendation.streamlit.app/)

### 🎬 Demo Preview - Content-Based Mode

Real output from the selected **Exp3** pipeline (`notebooks/06`):

```text
🔍 Seed: "Averting the climate crisis" (Al Gore)
─────────────────────────────────────────────────────────────
1. New thinking on the climate crisis                    0.3238
2. The case for optimism on climate change                0.2877
3. What comes after an inconvenient truth                 0.2730
4. Why I must speak out about climate change              0.2642
5. A critical look at geoengineering against climate…     0.2588
```

> Cosine scores are comparable **within** one feature set only - judge by ranking and relevance, not by absolute value.

---

## 🏗️ Architecture

The diagram reads in rows - **data preparation → content model → collaborative / hybrid / serving**:

```mermaid
flowchart LR
    A["📥 Raw Data<br/>4,005 talks"] --> B["🔍 EDA<br/>02"] --> C["🧹 Cleaning<br/>03"]

    D["🔤 TF-IDF<br/>04"] --> E["🎯 CB Engine<br/>05"] --> F["🧪 Feature Selection<br/>06 · Exp3"]

    G["👥 Interactions<br/>500 × 200"] --> H["🤝 CF Model<br/>08 · k = 20"] --> I["🔀 Hybrid Model<br/>09"] --> J["📊 Evaluation<br/>10 · CB wins"] --> K["🎙️ Streamlit App<br/>4 modes"]

    classDef raw fill:#ffebee,stroke:#c62828,color:#1b1f24
    classDef prep fill:#f5f5f5,stroke:#9e9e9e,color:#1b1f24
    classDef content fill:#fce4ec,stroke:#c2185b,color:#1b1f24
    classDef selected fill:#e0f2f1,stroke:#00695c,color:#1b1f24
    classDef model fill:#f1f8e9,stroke:#558b2f,color:#1b1f24
    classDef evaluation fill:#e3f2fd,stroke:#1565c0,color:#1b1f24
    classDef streamlit fill:#e8eaf6,stroke:#3949ab,color:#1b1f24

    class A raw
    class B,C prep
    class D,E content
    class F selected
    class G,H,I model
    class J evaluation
    class K streamlit
```

---

## 🧰 Tech Stack

| Layer | Libraries / Tools |
|-------|-------------------|
| **Data** | `pandas`, `numpy` |
| **ML / NLP** | `scikit-learn` (TF-IDF, cosine similarity), `scipy` (sparse matrices), `joblib` (serialization) |
| **UI** | `streamlit>=1.36` (native components + injected CSS) |
| **Reports** | `markdown-pdf` via `notebooks/markdown-to-pdf.ipynb` |
| **Environment** | Python 3.11+, Jupyter / VS Code |

---

## 💾 Data & Artifacts

```text
data/
├── raw/                     # committed (~89 MB)
│   ├── ted_talks_en.csv         # original Kaggle dataset (4,005 × 19)
│   └── ted_talks_selected.csv   # 12 selected columns (4,005 × 12)
│
├── processed/               # gitignored (large), except processed_data.md
│   ├── ted_talks_cleaned.csv    # final cleaned catalogue (4,005 × 16)
│   ├── ted_talks_cleaned_all.csv # audit file (original + cleaned text)
│   ├── tfidf_matrix_exp3.npz    # final sparse TF-IDF (4,005 × 23,643)
│   ├── cosine_sim_exp3.npy      # final dense similarity (4,005 × 4,005)
│   ├── tfidf_vectorizer_exp3.joblib
│   └── cf_model.joblib          # user-item, user means, similarity, k = 20
│
└── interaction/             # committed (~398 KB)
    ├── user_interactions.csv    # 9,778 simulated ratings (500 users × 200 talks)
    └── interaction_data.md      # schema, generation, statistics, limitations
```

| Key artifact | Shape / Size | Purpose |
|--------------|--------------|---------|
| `ted_talks_cleaned.csv` | 4,005 × 16 · 123 MB | Catalogue for every recommender and the UI |
| `tfidf_matrix_exp3.npz` | 4,005 × 23,643 · 1.6 MB | Final content-based feature matrix |
| `cosine_sim_exp3.npy` | 4,005 × 4,005 · 128 MB | Precomputed talk-to-talk similarity |
| `cf_model.joblib` | 2.8 MB | CF bundle (`user_item`, `user_means`, `sim_df`, `k`) |
| `user_interactions.csv` | 9,778 × 7 · 398 KB | Simulated ratings used by CF / hybrid / evaluation |

> **`data/processed/` is gitignored** because its largest files exceed 100 MB and can be fully regenerated by running notebooks `03 → 08`. **For deployment**, the essential artifacts (`ted_talks_cleaned.csv`, `tfidf_matrix_exp3.npz`, `tfidf_vectorizer_exp3.joblib`, `cf_model.joblib`, and `user_interactions.csv`) are hosted on **Hugging Face**. The app downloads them on the first run and caches them. `data/processed/processed_data.md` documents every step and is committed.

---

## 🧪 Pipeline Stages (Tasks 01–10)

### 1. EDA & Cleaning - Tasks 01–03
- 4,005 talks, 12 core columns selected, no duplicate `talk_id`s or URLs.
- 522 missing `speaker_occupation` values (13.03%) → filled with `"unknown"` instead of dropping rows.
- Lowercased, punctuation-free text; 10 short transcripts flagged; two combined-text variants built.
- **Output:** `ted_talks_cleaned.csv` (4,005 × 16) and an audit copy with original + cleaned text.

### 2. TF-IDF & Feature Selection - Tasks 04–06
- Baseline: TF-IDF over full text (title + tags + description + transcript), 366,288 terms.
- Four experiments compared on 5 seed talks with average tag Jaccard + qualitative review:

| Experiment | Fields | Vocabulary |
|------------|--------|-----------:|
| Exp1 | Title | 2,515 |
| Exp2 | Title + Tags | 7,508 |
| **Exp3 ✅** | **Title + Description + Tags** | **23,643** |
| Exp4 | Title + Description + Transcript + Tags | 363,947 |

- **Exp3 won** and became the production content model (~15× smaller than Exp4).

### 3. Simulated Interaction Data - Task 07
- **500 users × 200 talks = 100,000 cells, 9,778 ratings (90.22% sparse).**
- Generated with seed 42; each user has 2–3 preferred tags, and watch probability/rating both rise with tag overlap.
- Ratings 1–5 (mean 2.68), 7–36 per user (median 19); timestamps span 2023–2024.
- **Documented in full:** `data/interaction/interaction_data.md`.

### 4. Collaborative Filtering - Task 08
- User–item matrix (500 × 200) with `NaN` for unrated talks.
- Per-user means, mean-centring, then cosine similarity on centred vectors → 500 × 500 (signed, mean pairwise ≈ 0.0006).
- `recommend_for_user(user_id, top_n, k=20)`: similarity-weighted deviations, clipped to [1, 5], excluding already-rated talks.
- **Output:** `cf_model.joblib`.

### 5. Hybrid & Evaluation - Tasks 09–10
- Hybrid: exclude rated talks **before** min-max normalization, attach `cf_conf = min(n_raters/5, 1)`, fuse with α.
- **Leak-free per-user 70/30 split** → 7,059 train / 2,719 test interactions; relevance = rating ≥ 3; 489/500 users evaluable.
- Results on the matched 200-talk universe:

| Model | P@5 | R@5 | NDCG@5 | P@10 | R@10 | NDCG@10 |
|-------|----:|----:|-------:|-----:|-----:|--------:|
| **CB (α = 1.0) ✅** | **0.0397** | 0.0581 | **0.0476** | 0.0352 | 0.0986 | **0.0660** |
| CF (α = 0.0) | 0.0196 | 0.0309 | 0.0285 | 0.0196 | 0.0650 | 0.0426 |
| Hybrid (α = 0.5) | 0.0380 | 0.0588 | 0.0473 | 0.0335 | 0.0957 | 0.0642 |

- **Content-Based wins at α = 1.0** (P@5 **0.0397**, ~2.3× random); CF and hybrid add no measurable lift at 90% sparsity. This result drives the app's Personalized mode.

---

## 🎙️ Streamlit App (Tasks 11 & 12)

`app.py` wraps the trained models in one interface. Artifacts are loaded once per session with `@st.cache_data` / `@st.cache_resource`, so switching modes and re-querying are effectively instant.

| Mode | Sidebar Label | What it does |
|------|---------------|--------------|
| 1 | 🏠 **Home** | Dataset metrics (4,005 talks · 23,643 terms · 500 users · 200 CF talks) and an architecture summary |
| 2 | 🔍 **Content-based (seed talk)** | Fuzzy title resolution (`difflib`) + Exp3 cosine ranking; no user history needed |
| 3 | 🤝 **Hybrid (existing user)** | Pick a simulated user, a seed talk, and α (0–1); renders **CB / CF / Hybrid** in three tabs |
| 4 | 👤 **Personalized (rate-10)** | Rate 10 random talks → TF-IDF profile → CB recommendations (cold-start onboarding) |

### Personalized Mode
1. Ten random talks are drawn (`🔄 Regenerate talks` reshuffles them).
2. The user rates each 1–5; ratings are stored in `st.session_state`.
3. The app averages the TF-IDF vectors of talks rated ≥ 4 (fallback: top-rated), L2-normalises the profile, and scores the full catalogue.
4. Already-rated talks are excluded; top-N cards are returned with CB scores.

**Why CB-only?** Task 10 showed pure content-based filtering is the strongest model at 90% sparsity, so a profile-based CB query is the most accurate cold-start strategy.

### Premium UI
- Custom CSS injected via `st.markdown(<style>…)` - system-ui typography, generous spacing, floating stat tiles, a soft hero banner.
- Borderless recommendation cards (`.ted-card`): faded rank badge, bold title, lighter speaker meta, ~250-character description, minimalist tag pills, score block, and a pill "Open on TED" link.
- Tinted sidebar with spaced radio rows, pill buttons with hover lift, and hidden default menu/footer.
- **Dark-mode safe:** surfaces use `var(--secondary-background-color)` with neutral fallbacks; no hardcoded text colours.

### Graceful Fallbacks
- **Unknown seed title** → fuzzy-matched suggestion instead of a crash.
- **Unknown user / no rating history** → popularity fallback (top 10 by views).
- **`cf_model.joblib` version mismatch** → `try/except` around `joblib.load()` transparently rebuilds the model from `data/interaction/user_interactions.csv`.
- **Empty states** → helpful `st.info` / `st.error` messages.

---

## ⚙️ Installation & Run

```bash
# 1. Clone
git clone https://github.com/balabhadra3141/TED-TALK-RECOMMENDATION-SYSTEM.git
cd TED-TALK-RECOMMENDATION-SYSTEM

# 2. Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Launch the app
streamlit run app.py
```

Open **http://localhost:8501**.

### Requirements
- Python **3.11+**
- The app expects the Task 6 Exp3 artifacts, `cf_model.joblib`, and `ted_talks_cleaned.csv`. If `data/processed/` is empty, the app downloads the essential artifacts from Hugging Face on first run; they can also be regenerated with the notebooks below.

### Run the Notebooks

```bash
# Execute the full pipeline in order
jupyter nbconvert --execute notebooks/01_data_exploration.ipynb --to notebook --inplace
# … repeat through 10_model_evaluation.ipynb

# Regenerate all report PDFs
jupyter nbconvert --execute notebooks/markdown-to-pdf.ipynb --to notebook --inplace
```

Or open each notebook in Jupyter/VS Code and **Run All**. Notebook `03 → 06 → 07 → 08` is the minimum path to a runnable app.

### Deployment

The app is deployed from this repository to **Streamlit Community Cloud**, with the large artifacts served by **Hugging Face Datasets**.

- 🚀 **Live app:** [ted-talks-recommendation.streamlit.app](https://ted-talks-recommendation.streamlit.app/)
- 📦 **Deployment repository:** [balabhadra3141/TED-TALK-RECOMMENDATION-SYSTEM](https://github.com/balabhadra3141/TED-TALK-RECOMMENDATION-SYSTEM) — synced from the `balabhadra/deployment` branch

1. Push the code to GitHub **without** `data/processed/` - the large artifacts stay out of the repository.
2. Log in to [Streamlit Community Cloud](https://share.streamlit.io/).
3. Select the repository and set `app.py` as the main file.
4. Click **Deploy**.

📖 **Full step-by-step guide:** [`deployment.md`](deployment.md) - includes the one-time Hugging Face upload and troubleshooting.

🔁 **Copying this project into your own repository?** [`SYNC_GIT_GUIDE.md`](SYNC_GIT_GUIDE.md) shows how to clone the `balabhadra/deployment` branch into your own GitHub `main` and keep it synced with future updates.

---

## 📁 Project Structure

```text
ted-talks-recommender/
├── 🎙️ app.py                        # Streamlit app - 4 modes, caching, custom CSS
├── 📦 src/
│   ├── loaders.py                    # cached artefact loaders (talks, CB, CF)
│   ├── cb.py                         # content-based search + profile builder
│   ├── cf.py                         # mean-centred user-based CF
│   ├── hybrid.py                     # confidence-weighted hybrid fusion
│   └── ui.py                         # premium card rendering
├── 📓 notebooks/
│   ├── 01_data_exploration.ipynb
│   ├── 02_eda_data_quality.ipynb
│   ├── 03_data_cleaning_preprocessing.ipynb
│   ├── 04_tfidf_vectorization.ipynb
│   ├── 05_content_based_recommendation.ipynb
│   ├── 06_feature_selection_evaluation.ipynb
│   ├── 07_user_interaction_data.ipynb.ipynb
│   ├── 08_collaborative_filtering.ipynb
│   ├── 09_hybrid_recommendation.ipynb
│   ├── 10_model_evaluation.ipynb
│   ├── markdown-to-pdf.ipynb          # reports/*.md → reports/pdf/*.pdf
│   └── upload-dataset-to-HF.ipynb     # one-time artifact upload to Hugging Face
├── 📊 data/
│   ├── raw/                          # committed source CSVs
│   ├── processed/                    # gitignored artifacts + processed_data.md
│   └── interaction/                  # user_interactions.csv + interaction_data.md
├── 📄 reports/
│   ├── task_01…12_observations.md    # one report per task
│   └── pdf/                          # generated PDFs
├── 📋 requirements.txt
├── 🚫 .gitignore
├── 📖 deployment.md                  # Streamlit Cloud + Hugging Face deployment guide
├── 🔁 SYNC_GIT_GUIDE.md              # copy this branch to your repo + sync updates
└── 📖 README.md
```

---

## 📄 Reports

Every notebook and the app have a written report; PDFs are generated into `reports/pdf/` by `notebooks/markdown-to-pdf.ipynb`.

| Task | Markdown | PDF |
|------|----------|-----|
| 01 | [task_01_observations.md](reports/task_01_observations.md) | [task_01_observations.pdf](reports/pdf/task_01_observations.pdf) |
| 02 | [task_02_observations.md](reports/task_02_observations.md) | [task_02_observations.pdf](reports/pdf/task_02_observations.pdf) |
| 03 | [task_03_observations.md](reports/task_03_observations.md) | [task_03_observations.pdf](reports/pdf/task_03_observations.pdf) |
| 04 | [task_04_observations.md](reports/task_04_observations.md) | [task_04_observations.pdf](reports/pdf/task_04_observations.pdf) |
| 05 | [task_05_observations.md](reports/task_05_observations.md) | [task_05_observations.pdf](reports/pdf/task_05_observations.pdf) |
| 06 | [task_06_observations.md](reports/task_06_observations.md) | [task_06_observations.pdf](reports/pdf/task_06_observations.pdf) |
| 07 | [task_07_observations.md](reports/task_07_observations.md) | [task_07_observations.pdf](reports/pdf/task_07_observations.pdf) |
| 08 | [task_08_observations.md](reports/task_08_observations.md) | [task_08_observations.pdf](reports/pdf/task_08_observations.pdf) |
| 09 | [task_09_observations.md](reports/task_09_observations.md) | [task_09_observations.pdf](reports/pdf/task_09_observations.pdf) |
| 10 | [task_10_observations.md](reports/task_10_observations.md) | [task_10_observations.pdf](reports/pdf/task_10_observations.pdf) |
| 11 | [task_11_observations.md](reports/task_11_observations.md) | [task_11_observations.pdf](reports/pdf/task_11_observations.pdf) |
| 12 | [task_12_observations.md](reports/task_12_observations.md) | [task_12_observations.pdf](reports/pdf/task_12_observations.pdf) |

Supporting data docs: [`data/processed/processed_data.md`](data/processed/processed_data.md) and [`data/interaction/interaction_data.md`](data/interaction/interaction_data.md).

---

## 🔮 Future Roadmap

| Priority | Item | Description |
|----------|------|-------------|
| ✅ Done | **Deployment - Task 12** | Live on [Streamlit Community Cloud](https://ted-talks-recommendation.streamlit.app/), served from the deployment repository with Hugging Face artifacts |
| 🟡 Medium | **Semantic Search** | Sentence-BERT embeddings for meaning-level similarity beyond lexical TF-IDF |
| 🟡 Medium | **Diversity Reranking** | Maximal Marginal Relevance (MMR) to avoid near-duplicate recommendations |
| 🟢 Low | **Persistent Profiles** | Store user ratings so Personalized mode survives across sessions |
| 🟢 Low | **Explainability** | Highlight the matching tags/phrases behind each recommendation |

---

## 🙏 Acknowledgments & Contact

| Resource | Link |
|----------|------|
| **Live App** | [ted-talks-recommendation.streamlit.app](https://ted-talks-recommendation.streamlit.app/) |
| **Deployment repository** | [balabhadra3141/TED-TALK-RECOMMENDATION-SYSTEM](https://github.com/balabhadra3141/TED-TALK-RECOMMENDATION-SYSTEM) |
| **Dataset** | [TED Ultimate Dataset on Kaggle](https://www.kaggle.com/datasets/miguelcorraljr/ted-ultimate-dataset/data) |
| **TED Talks** | [ted.com/talks](https://www.ted.com/talks) |
| **TF-IDF reference** | [scikit-learn documentation](https://scikit-learn.org/stable/modules/feature_extraction.html#tfidf-term-weighting) |
| **Cosine similarity** | [Wikipedia](https://en.wikipedia.org/wiki/Cosine_similarity) |

<p align="center">
  <a href="https://github.com/balabhadra3141">
    <img src="https://img.shields.io/badge/GitHub-balabhadra3141-100000?style=for-the-badge&logo=github&logoColor=white" alt="GitHub">
  </a>
</p>

<p align="center">
  <b>Made with ❤️ for TED enthusiasts everywhere</b><br>
  <sub>Star ⭐ this repo if you found it helpful!</sub>
</p>
