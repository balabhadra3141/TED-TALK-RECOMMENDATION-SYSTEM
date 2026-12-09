# Processed Data Documentation

This folder holds the datasets and model artifacts produced by the notebook pipeline (Tasks 1–10) and everything the Streamlit app (Task 11) loads. Most files are too large for GitHub, so they are **gitignored and must be regenerated** by running the notebooks in order. The written reports live in `reports/` at the project root and are committed.

The simulated interaction data lives in a sibling folder and is documented separately in [`../interaction/interaction_data.md`](../interaction/interaction_data.md).

This document is the single source of truth for:

- what each notebook **takes in**
- what it **produces**
- what the data **looks like after that step**
- which later notebook or component **uses it**

---

## ✅ Final Deliverables at a Glance

| Purpose | File | Produced by |
|---------|------|-------------|
| **Final cleaned dataset** | `data/processed/ted_talks_cleaned.csv` | Notebook 03 |
| **Final recommender matrix** | `data/processed/cosine_sim_exp3.npy` | Notebook 06 |
| **Final TF-IDF matrix** | `data/processed/tfidf_matrix_exp3.npz` | Notebook 06 |
| **Final fitted vectorizer** | `data/processed/tfidf_vectorizer_exp3.joblib` | Notebook 06 |
| **CF model bundle** | `data/processed/cf_model.joblib` | Notebook 08 |
| **Simulated interactions** | `data/interaction/user_interactions.csv` | Notebook 07 |
| **Audit copy (original + cleaned text)** | `data/processed/ted_talks_cleaned_all.csv` | Notebook 03 |
| **All task reports** | `reports/task_01…11_observations.md` + `reports/pdf/*.pdf` | Notebooks 01–10 + Task 11 app + `markdown-to-pdf.ipynb` |

> **Use the `*_exp3` artifacts for recommendations.** The non-suffixed `tfidf_matrix.npz` / `cosine_sim.npy` / `tfidf_vectorizer.joblib` are the Task 4 **baseline** (full transcript text) and are kept only so the Task 4 experiment and the Task 6 comparison can be reproduced.

---

## 🔄 Data Flow Overview

| Step | Notebook | Input | Output | Used by |
|------|----------|-------|--------|---------|
| 1 | `01_data_exploration.ipynb` | `data/raw/ted_talks_en.csv` | `data/raw/ted_talks_selected.csv` | 02, 03 |
| 2 | `02_eda_data_quality.ipynb` | `data/raw/ted_talks_selected.csv` | *None* (analysis + inline charts) | Findings guide 03 |
| 3 | `03_data_cleaning_preprocessing.ipynb` | `data/raw/ted_talks_selected.csv` | `ted_talks_cleaned_all.csv`, `ted_talks_cleaned.csv` | 04–10 + app |
| 4 | `04_tfidf_vectorization.ipynb` | `ted_talks_cleaned.csv` | `tfidf_matrix.npz`, `cosine_sim.npy`, `tfidf_vectorizer.joblib` | 05 (baseline), 06 (comparison) |
| 5 | `05_content_based_recommendation.ipynb` | `ted_talks_cleaned.csv` + Task 4 artifacts | *None* (`recommend_talks()` lives in the notebook) | 06, `src/cb.py` → app |
| 6 | `06_feature_selection_evaluation.ipynb` | `ted_talks_cleaned.csv` | `tfidf_matrix_exp3.npz`, `cosine_sim_exp3.npy`, `tfidf_vectorizer_exp3.joblib`, `reports/task_06_observations.md` | **Final recommender**, 09, 10, app |
| 7 | `07_user_interaction_data.ipynb.ipynb` | `ted_talks_cleaned.csv` | `data/interaction/user_interactions.csv` | 08, 09, 10, app |
| 8 | `08_collaborative_filtering.ipynb` | `user_interactions.csv` + `ted_talks_cleaned.csv` | `cf_model.joblib` | 09, 10, app |
| 9 | `09_hybrid_recommendation.ipynb` | `ted_talks_cleaned.csv` + Exp3 artifacts + `cf_model.joblib` | *None new* (rewrites the CB/CF artifacts only if missing) | 10, app |
| 10 | `10_model_evaluation.ipynb` | `ted_talks_cleaned.csv` + `user_interactions.csv` + Exp3 artifacts + `cf_model.joblib` | *None* (metrics inline) → `reports/task_10_observations.md` | Model decision, app |
| 11 | `app.py` (+ `src/`) | All of the above | *None* (UI only; ratings stay in `st.session_state`) | End user, deployment |

### What the dataset looks like after each step

| After notebook | Rows | Columns | State |
|----------------|-----:|--------:|-------|
| 01 | 4,005 | 12 | Selected + renamed columns, list/dict fields flattened |
| 02 | 4,005 | 12 | **Unchanged** — quality findings only |
| 03 | 4,005 | 20 (audit) / 16 (final) | Cleaned text, flags, combined text fields |
| 04 | 4,005 | 16 | **Unchanged** — baseline TF-IDF + similarity artifacts added |
| 05 | 4,005 | 16 | **Unchanged** — reusable recommendation function added |
| 06 | 4,005 | 16 | **Unchanged** — final Exp3 artifacts + Task 6 report added, Exp3 selected |
| 07 | 4,005 | 16 | **Unchanged** — separate `500 × 200` interaction file created (9,778 ratings) |
| 08 | 4,005 | 16 | **Unchanged** — mean-centered CF bundle written to `cf_model.joblib` |
| 09 | 4,005 | 16 | **Unchanged** — no new files; hybrid logic lives in the notebook |
| 10 | 4,005 | 16 | **Unchanged** — evaluation only; CB (α = 1.0) selected |
| 11 | 4,005 | 16 | **Unchanged** — Streamlit UI reads the artifacts; writes nothing |

---

## 📁 Folder Layout

```text
data/
├── raw/
│   ├── ted_talks_en.csv              # 46 MB  - original Kaggle download (4005 × 19)
│   └── ted_talks_selected.csv        # 43 MB  - 12 selected columns (4005 × 12)
│
├── processed/
│   ├── processed_data.md             # this document (safe to commit)
│   │
│   ├── ted_talks_cleaned_all.csv     # 165 MB - audit file (4005 × 20)
│   ├── ted_talks_cleaned.csv         # 123 MB - FINAL cleaned dataset (4005 × 16)
│   │
│   ├── tfidf_matrix_exp3.npz         # 1.6 MB - FINAL sparse TF-IDF (4005 × 23,643)
│   ├── cosine_sim_exp3.npy           # 128 MB - FINAL dense similarity (4005 × 4005)
│   ├── tfidf_vectorizer_exp3.joblib  # 0.6 MB - FINAL fitted vectorizer
│   │
│   ├── cf_model.joblib               # 2.8 MB - FINAL CF bundle (user-item, means, similarity, k=20)
│   │
│   ├── tfidf_matrix.npz              # 22 MB  - baseline sparse TF-IDF (4005 × 366,288)
│   ├── cosine_sim.npy                # 128 MB - baseline dense similarity (4005 × 4005)
│   ├── tfidf_vectorizer.joblib       # 10 MB  - baseline fitted vectorizer
│   │
│   ├── user_item_matrix.pkl          # legacy 50 × 200 matrix (superseded, see Notes)
│   └── user_similarity_matrix.pkl    # legacy 50 × 50 matrix (superseded, see Notes)
│
└── interaction/
    ├── interaction_data.md           # interaction documentation (safe to commit)
    └── user_interactions.csv         # 500 users × 200 talks, 9,778 simulated ratings (Task 7)

reports/                              # committed (not gitignored)
├── task_01_observations.md           # one report per task (01–11)
├── task_02_observations.md
├── …
├── task_10_observations.md
├── task_11_observations.md
└── pdf/                              # generated by markdown-to-pdf.ipynb
    ├── task_01_observations.pdf
    └── … (one PDF per report)
```

---

## 1️⃣ `01_data_exploration.ipynb`

### Input

| File | Shape | Size | Description |
|------|------:|-----:|-------------|
| `data/raw/ted_talks_en.csv` | 4,005 × 19 | 46 MB | Original Kaggle **TED Ultimate Dataset** (English talks) |

### Processing

- Inspects rows, columns, dtypes, missing values, duplicates, and unique talk IDs.
- Selects 12 core columns from the original 19.
- Renames `speaker_1` → `speaker`, `topics` → `tags`, `occupations` → `speaker_occupation`.
- Parses dictionary/list strings into plain comma-separated values.
- **No rows are dropped and no values are imputed** — cleaning decisions are deferred to Task 3.

### Output

| File | Shape | Size | Description |
|------|------:|-----:|-------------|
| `data/raw/ted_talks_selected.csv` | 4,005 × 12 | 43 MB | Analysis-ready subset used by all later notebooks |

**Columns (12):** `talk_id`, `title`, `speaker`, `speaker_occupation`, `description`, `tags`, `transcript`, `url`, `views`, `duration`, `published_date`, `event`

### Final processed data after this notebook

A 4,005 × 12 table. All core text and URL fields are complete, and every talk has a transcript. `speaker_occupation` still has **522 missing values (13.03%)**, deliberately left for Task 3. There are no duplicate rows, duplicate `talk_id`s, or duplicate URLs.

> Note: notebook 01's inline `isnull()` output is stale relative to the saved file. The authoritative count — 522 missing `speaker_occupation` values — is confirmed in notebooks 02 and 03 and in `ted_talks_selected.csv` itself.

### Where it is used

- **Notebook 02** — EDA and data-quality assessment.
- **Notebook 03** — the only source for cleaning.

---

## 2️⃣ `02_eda_data_quality.ipynb`

### Input

| File | Shape | Size |
|------|------:|-----:|
| `data/raw/ted_talks_selected.csv` | 4,005 × 12 | 43 MB |

### Processing

- Missing-value and duplicate analysis.
- Description/transcript word-count statistics.
- Tag frequency analysis (31,700 mentions, 457 unique tags).
- Duration and views distributions.
- Charts are rendered inline in the notebook.

### Output

**No files are written.** The notebook is analysis-only and intentionally does not modify the dataset.

### Final processed data after this notebook

**The dataset is unchanged** (4,005 × 12). The value produced is the quality report that drives Task 3 decisions:

| Finding | Consequence in Task 3 |
|---------|-----------------------|
| `speaker_occupation` missing in 522 rows (13.03%) | Fill with `"unknown"` instead of dropping rows |
| 10 transcripts < 50 words | Keep + flag with `is_short_transcript` |
| No missing/duplicate core text | No row removal needed |
| Tags are free-form, mixed case | Lowercase, deduplicate, re-join |
| Views heavily skewed | Log-transform before any future popularity ranking |

### Where it is used

- **Notebook 03** — cleaning plan and documented decisions.

---

## 3️⃣ `03_data_cleaning_preprocessing.ipynb`

### Input

| File | Shape | Size |
|------|------:|-----:|
| `data/raw/ted_talks_selected.csv` | 4,005 × 12 | 43 MB |

### Processing

1. Coerce text columns to strings; empty/`"nan"`/`"none"` → `""`.
2. Fill missing `speaker_occupation` with `"unknown"`.
3. Deduplicate on `talk_id` (safe-guard; 0 rows removed).
4. Clean `title`, `description`, `transcript`, `tags`:
   - lowercase
   - remove URLs and HTML tags
   - remove TED noise markers (`(laughter)`, `(applause)`, `(music)`, `(audience)`, `(mechanical noises)`)
   - replace punctuation with spaces
   - collapse whitespace
5. Deduplicate tags and re-join with `, `.
6. Add `transcript_word_count` and `is_short_transcript`.
7. Build two combined text fields:
   - `combined_text` — plain `title + tags + description + transcript`
   - `combined_text_prefixed` — `title: … tags: … description: … transcript: …`

### Outputs

| File | Shape | Size | Description |
|------|------:|-----:|-------------|
| `data/processed/ted_talks_cleaned_all.csv` | 4,005 × 20 | 165 MB | **Audit file** — original + cleaned columns, flags, combined text |
| `data/processed/ted_talks_cleaned.csv` | 4,005 × 16 | 123 MB | **Final cleaned dataset** used by all later notebooks |

**Audit columns (20):** the 12 originals + `title_clean`, `description_clean`, `transcript_clean`, `tags_clean`, `combined_text`, `combined_text_prefixed`, `transcript_word_count`, `is_short_transcript`

**Final columns (16):** `talk_id`, `title`, `speaker`, `speaker_occupation`, `description`, `tags`, `transcript`, `url`, `views`, `duration`, `published_date`, `event`, `transcript_word_count`, `is_short_transcript`, `combined_text`, `combined_text_prefixed`

> In the final file, the cleaned `*_clean` columns are renamed back to `title`, `description`, `tags`, `transcript`. The original text survives only in `ted_talks_cleaned_all.csv`.

### Final processed data after this notebook

**4,005 rows × 16 columns**, fully cleaned and analysis-ready:

- 0 missing values (occupation filled with `"unknown"`)
- 0 duplicate rows / `talk_id` / `url`
- 10 rows flagged `is_short_transcript = True`
- `title`, `description`, `tags`, and `transcript` are lowercase, punctuation-free, and noise-free (`speaker` and `url` keep their original form)
- Two combined text variants ready for vectorization

### Where it is used

- **Notebook 04** — TF-IDF on `combined_text_prefixed`.
- **Notebook 05** — loads the dataset + artifacts for `recommend_talks()`.
- **Notebook 06** — builds all four feature experiments from `title`, `description`, `tags`, `transcript`.
- **Notebooks 07–10** — talk metadata (`talk_id`, `title`, `tags`) for interaction data, CF output, hybrid, and evaluation.
- **Streamlit app (Task 11)** — titles, speakers, tags, views, URLs for display and filters.

---

## 4️⃣ `04_tfidf_vectorization.ipynb`

### Input

| File | Shape | Size |
|------|------:|-----:|
| `data/processed/ted_talks_cleaned.csv` | 4,005 × 16 | 123 MB |

### Processing

```python
TfidfVectorizer(
    stop_words="english",
    ngram_range=(1, 2),
    min_df=2,
    max_df=0.9,
)
```

- Fit on **`combined_text_prefixed`** (title + tags + description + transcript).
- Cosine similarity computed on the full sparse matrix.
- Diagonal set to `0.0` so a talk never recommends itself.

### Outputs (Baseline — not the final recommender)

| File | Shape | Size | Description |
|------|------:|-----:|-------------|
| `data/processed/tfidf_matrix.npz` | 4,005 × 366,288 | 22 MB | Sparse TF-IDF, 3,123,292 non-zeros |
| `data/processed/cosine_sim.npy` | 4,005 × 4,005 | 128 MB | Dense `float64` similarity, diagonal = 0 |
| `data/processed/tfidf_vectorizer.joblib` | — | 10 MB | Fitted vectorizer |

### Final processed data after this notebook

The cleaned dataset is **unchanged**. Added artifacts represent the **full-text baseline** (transcripts included). Observed limitations:

- Frequent names beat topics (`tipper` ranked above `climate`).
- Numeric tokens (`000`, `000 morning`, …) polluted the vocabulary.
- Education/creativity seed drifted off-topic by rank 3.
- Absolute cosine scores are low (0.13–0.17) because transcripts are long.

### Where it is used

- **Notebook 05** — loads these artifacts to power `recommend_talks()`.
- **Notebook 06** — the full-text setup corresponds closely to Exp4 (it uses the field-prefixed variant, so the vocabulary differs slightly) and serves as the comparison baseline.
- **Not for production** — Task 6 supersedes these with Exp3 artifacts.

---

## 5️⃣ `05_content_based_recommendation.ipynb`

### Input

| File | Shape | Size |
|------|------:|-----:|
| `data/processed/ted_talks_cleaned.csv` | 4,005 × 16 | 123 MB |
| `data/processed/tfidf_matrix.npz` | 4,005 × 366,288 | 22 MB |
| `data/processed/cosine_sim.npy` | 4,005 × 4,005 | 128 MB |
| `data/processed/tfidf_vectorizer.joblib` | — | 10 MB |

> If the three artifacts are missing, the notebook rebuilds them once and saves them back.

### Processing

- Defines `recommend_talks(title, top_n=5)`.
- Title resolution: **exact** (case-insensitive) → **partial/substring** → **fuzzy suggestion** (`difflib`).
- Validates `top_n` ∈ `[1, 20]`.
- Excludes the seed talk from its own recommendations.
- Returns a readable DataFrame: `Rank`, `Talk ID`, `Recommended Title`, `Similarity Score`.
- Tested with exact, different-case, partial, ambiguous, typo, invalid `top_n`, and custom `top_n` cases.

### Output

**No files are written.** The reusable function lives in the notebook; all test outputs are stored inline.

### Final processed data after this notebook

**The dataset and artifacts are unchanged.** The added value is the tested recommendation API and its documented matching/validation behavior.

### Where it is used

- **Notebook 06** — reuses the same matching logic in its experiment-aware `recommend(title, experiment, top_n)`.
- **Streamlit app (Task 11)** — the matching logic is ported into `src/cb.py` and exposed through the UI.

---

## 6️⃣ `06_feature_selection_evaluation.ipynb`

### Input

| File | Shape | Size |
|------|------:|-----:|
| `data/processed/ted_talks_cleaned.csv` | 4,005 × 16 | 123 MB |

### Processing

Builds four TF-IDF + cosine pipelines **in memory** and compares them on 5 seed talks:

| Experiment | Columns | Vocabulary |
|------------|---------|-----------:|
| Exp1 | `title` | 2,515 |
| Exp2 | `title` + `tags` | 7,508 |
| **Exp3 ✅** | **`title` + `description` + `tags`** | **23,643** |
| Exp4 | `title` + `description` + `transcript` + `tags` | 363,947 |

Evaluation:

- **Average Tag Jaccard** between seed and recommended talks.
- **Qualitative review** of top-5 recommendations for each seed.
- Cosine scores compared only within each pipeline.

**Selected: Exp3 — Title + Description + Tags.**

### Outputs (Final Recommender Artifacts + Report)

| File | Shape | Size | Description |
|------|------:|-----:|-------------|
| `data/processed/tfidf_matrix_exp3.npz` | 4,005 × 23,643 | 1.6 MB | Sparse TF-IDF, 200,047 non-zeros |
| `data/processed/cosine_sim_exp3.npy` | 4,005 × 4,005 | 128 MB | Dense `float64` similarity, diagonal = 0 |
| `data/processed/tfidf_vectorizer_exp3.joblib` | — | 0.6 MB | Fitted Exp3 vectorizer |
| `reports/task_06_observations.md` | — | 4.6 KB | Written report: setup, comparison tables, evaluation, justification |

> PDFs for every report (including this one) are generated by `notebooks/markdown-to-pdf.ipynb` into `reports/pdf/` using the `markdown-pdf` package. The `reports/` files are committed, unlike the large `data/processed/` artifacts.

### Final processed data after this notebook

**This is the final state of the processed text data:**

- Cleaned dataset: `ted_talks_cleaned.csv` (4,005 × 16)
- Final feature set: **title + description + tags**
- Final matrix: 4,005 × 23,643 (200,047 non-zeros)
- Final similarity: 4,005 × 4,005, self-similarity = 0
- Task 6 report: `reports/task_06_observations.md` (PDF in `reports/pdf/`)
- Exp3 is ~15× smaller than the Exp4 vocabulary and builds in under a second

### Where it is used

- **Notebook 09** — content-based component of the hybrid recommender.
- **Notebook 10** — CB baseline in the held-out evaluation.
- **Streamlit app (Task 11)** — fast similarity lookups via `src/cb.py`.
- **Submission/review** — `reports/task_01…11_observations.md` and `reports/pdf/*.pdf` document each task's method, results, and decisions.

---

## 7️⃣ `07_user_interaction_data.ipynb.ipynb`

### Input

| File | Shape | Size |
|------|------:|-----:|
| `data/processed/ted_talks_cleaned.csv` | 4,005 × 16 | 123 MB |

### Processing

All randomness is seeded (`np.random.seed(42)`), so the file is reproducible.

1. Sample **200 talks** from the cleaned catalogue (`random_state=42`) and read their `talk_id`, `title`, `tags`.
2. Parse tags to lowercase; the sample contains **323 unique tags**.
3. Create **500 users** (`U0001`–`U0500`) and assign each **2–3 preferred tags** at random.
4. Simulate every user × talk pair:
   - `p_watch = 0.08 + 0.30 × overlap` (overlap = shared preferred tags) → **8%** base watch rate, so ~90% sparsity overall.
   - `rating = clip(round(2.5 + 0.8 × overlap + N(0, 0.7)), 1, 5)`.
   - `liked = rating ≥ 4`.
   - `saved = rating == 5`, or `rating == 4` with 30% probability.
   - `watch_pct = clip(N(0.2 + 0.15 × rating, 0.15), 0, 1)`, rounded to 2 dp.
   - `timestamp` drawn uniformly from **2023-01-01 → 2024-12-30**.
5. Write the interaction table to CSV.
6. Pivot to a **500 × 200 user–item matrix** (`NaN` = not watched) for analysis.
7. Answer the six task questions: unique users/talks, top-rated talks (min 5 ratings), most active users, most interacted talks, missing-rating meaning, CF usage.
8. Sanity-check that all 500 users are present and each has at least 3 ratings.

### Output

| File | Shape | Size | Description |
|------|------:|-----:|-------------|
| `data/interaction/user_interactions.csv` | 9,778 × 7 | 398 KB | Simulated interactions (`user_id`, `talk_id`, `rating`, `liked`, `saved`, `watch_pct`, `timestamp`) |

> The full interaction dataset — schema, distributions, generation formulas, and limitations — is documented in [`../interaction/interaction_data.md`](../interaction/interaction_data.md).

### Final processed data after this notebook

The cleaned catalogue is **unchanged**. A separate interaction file is added:

- 9,778 ratings from 500 users over 200 talks (**90.22% sparse**)
- 7–36 ratings per user (median 19); 33–79 per talk (median 48)
- Rating mix: 1 → 553, 2 → 3,531, 3 → 4,261, 4 → 1,315, 5 → 118 (mean 2.68)
- 14.66% liked, 5.26% saved, mean `watch_pct` 0.60

### Where it is used

- **Notebook 08** — builds the user–item matrix and CF model.
- **Notebook 09** — CF signal for the hybrid recommender.
- **Notebook 10** — per-user train/test split for evaluation.
- **Streamlit app (Task 11)** — user selection, CF/hybrid scores, and rater counts.

---

## 8️⃣ `08_collaborative_filtering.ipynb`

### Input

| File | Shape | Size |
|------|------:|-----:|
| `data/interaction/user_interactions.csv` | 9,778 × 7 | 398 KB |
| `data/processed/ted_talks_cleaned.csv` (`talk_id`, `title`) | 4,005 × 16 | 123 MB |

### Processing

1. Pivot interactions into a **500 × 200** user–item matrix (`NaN` = unrated).
2. Compute per-user means over rated talks (2.10–3.23, median 2.67).
3. **Mean-centre** each user's ratings and fill unrated cells with `0.0` ("this user's average").
4. Cosine similarity on the centred vectors → **500 × 500** matrix, diagonal set to 0.
5. `recommend_for_user(user_id, top_n=5, k_neighbors=20)`:
   - validates the user and `top_n`;
   - takes the top-20 most similar users;
   - predicts `dev̂ = Σ sim · (r − r̄) / Σ|sim|`, then `r̂ = clip(r̄_u + dev̂, 1, 5)`;
   - excludes talks the user already rated and returns a sorted top-N list.

### Output

| File | Size | Description |
|------|-----:|-------------|
| `data/processed/cf_model.joblib` | 2.8 MB | Bundle: `user_item` (500 × 200), `user_means` (500,), `sim_df` (500 × 500), `k = 20` |

### Final processed data after this notebook

The catalogue and interaction file are **unchanged**. The CF bundle is added:

- Similarity is **signed** after mean-centring: range **−0.596 → 0.473**, average pairwise **0.0006**
- **84.8%** of user pairs share at least one co-rated talk
- Recommendations are graded (e.g. U0001's top score ≈ 3.63), not tied at 4.0/5.0

> `data/processed/user_item_matrix.pkl` (50 × 200) and `user_similarity_matrix.pkl` (50 × 50) are leftovers from an earlier 50-user draft of Task 7. They are **not** written by the current notebooks and are superseded by `cf_model.joblib`; they can be deleted safely.

### Where it is used

- **Notebook 09** — CF component of the hybrid recommender.
- **Notebook 10** — CF and hybrid baselines in the evaluation.
- **Streamlit app (Task 11)** — `src/cf.py` and the Hybrid mode.

---

## 9️⃣ `09_hybrid_recommendation.ipynb`

### Input

| File | Shape | Size |
|------|------:|-----:|
| `data/processed/ted_talks_cleaned.csv` | 4,005 × 16 | 123 MB |
| `data/processed/tfidf_matrix_exp3.npz` / `cosine_sim_exp3.npy` / `tfidf_vectorizer_exp3.joblib` | 4,005 × 23,643 / 4,005 × 4,005 / — | 1.6 MB / 128 MB / 0.6 MB |
| `data/processed/cf_model.joblib` | — | 2.8 MB |

### Processing

1. Load the CB artifacts (Exp3) and the CF bundle.
2. Generate a CB top-N list for a seed title and a CF top-N list for a user.
3. Remove talks the user already rated from **both** lists **before** normalization.
4. Min-max scale each remaining list to `[0, 1]`.
5. Attach CF confidence: `cf_conf = min(n_raters / 5, 1)` (0 outside the CF universe).
6. Score `hybrid = α × cb_norm + (1 − α) × cf_norm × cf_conf`, merge duplicates, sort.
7. Sweep α (1.0 → 0.0) and run invalid-input tests.

### Output

**No new files.** If a CB artifact or `cf_model.joblib` is missing, the notebook rebuilds it and writes to the same paths as notebooks 06/08.

### Final processed data after this notebook

**The datasets and artifacts are unchanged.** The deliverable is the validated hybrid logic and its α-sensitivity behaviour, documented in `reports/task_09_observations.md`.

### Where it is used

- **Notebook 10** — hybrid is one of the evaluated models.
- **Streamlit app (Task 11)** — `src/hybrid.py` powers the Hybrid mode's third tab.

---

## 🔟 `10_model_evaluation.ipynb`

### Input

| File | Shape | Size |
|------|------:|-----:|
| `data/processed/ted_talks_cleaned.csv` | 4,005 × 16 | 123 MB |
| `data/interaction/user_interactions.csv` | 9,778 × 7 | 398 KB |
| `data/processed/tfidf_matrix_exp3.npz` / `cosine_sim_exp3.npy` / `tfidf_vectorizer_exp3.joblib` | 4,005 × 23,643 / 4,005 × 4,005 / — | 1.6 MB / 128 MB / 0.6 MB |
| `data/processed/cf_model.joblib` | — | 2.8 MB |

### Processing

1. Hold out **30%** of each user's ratings (seeded, per user) → **7,059 train / 2,719 test** interactions.
2. Recompute the CF matrices on **train only** (no leakage).
3. Define relevance as **rating ≥ 3**; **489 / 500** users are evaluable (avg 3.30 relevant held-out talks each).
4. Score the 200-talk candidate universe with:
   - **CB** — TF-IDF profile averaged from train talks rated ≥ 4 (fallback: top-rated);
   - **CF** — mean-centred user-based predictions;
   - **Hybrid** — α grid `{0.0, 0.3, 0.5, 0.7, 1.0}`.
5. Compute **P@5/10, R@5/10, NDCG@5/10**.

### Output

**No files are written.** Metrics and per-model tables are inline; the written summary is `reports/task_10_observations.md` (PDF in `reports/pdf/`).

### Final processed data after this notebook

**The data is unchanged.** The decision is recorded: at 90% sparsity, **pure Content-Based (α = 1.0)** is the strongest configuration, which is why the app's Personalized mode serves CB-only recommendations.

### Where it is used

- **Streamlit app (Task 11)** — justifies the Personalized mode design.
- **README / submission** — headline results and model choice.

---

## 1️⃣1️⃣ `app.py` + `src/` (Task 11)

### Input

All artifacts above: `ted_talks_cleaned.csv`, the Exp3 CB artifacts, `cf_model.joblib`, and `user_interactions.csv`.

### Processing

- Cached loaders (`src/loaders.py`) use `@st.cache_data` for the catalogue/index and `@st.cache_resource` for the CB and CF models, so artifacts load once per session.
- Four sidebar modes: **Home**, **Content-based**, **Hybrid** (α slider + 3 tabs), **Personalized** (rate 10 → TF-IDF profile).
- Logic lives in `src/cb.py`, `src/cf.py`, `src/hybrid.py`; rendering in `src/ui.py`.
- If `cf_model.joblib` cannot be unpickled (pandas version mismatch), the CF model is rebuilt from `user_interactions.csv` in memory.

### Output

**No files are written.** User ratings are kept in `st.session_state` and reset when the session ends.

### Final processed data after this notebook

**All artifacts are unchanged.** The app is a read-only consumer of the pipeline.

### Where it is used

- **End user / deployment (Task 12)** — run with `streamlit run app.py`.

---

## 🧭 Which File Should I Use?

| Goal | Files |
|------|-------|
| **Generate recommendations (final)** | `ted_talks_cleaned.csv` + `cosine_sim_exp3.npy` |
| **Personalized / profile recommendations** | `tfidf_matrix_exp3.npz` + `tfidf_vectorizer_exp3.joblib` |
| **Collaborative filtering** | `cf_model.joblib` + `data/interaction/user_interactions.csv` |
| **Hybrid recommendations** | All Exp3 artifacts + `cf_model.joblib` |
| Vectorize a **new** query/title | `tfidf_vectorizer_exp3.joblib` |
| Inspect raw vs cleaned text | `ted_talks_cleaned_all.csv` |
| Understand the simulated ratings | `../interaction/interaction_data.md` |
| Reproduce the **Task 4 baseline** | `tfidf_matrix.npz`, `cosine_sim.npy`, `tfidf_vectorizer.joblib` |
| Read or submit a task report | `reports/task_XX_observations.md`, `reports/pdf/task_XX_observations.pdf` |
| Export all reports to PDF | Run `notebooks/markdown-to-pdf.ipynb` |
| Rebuild everything from scratch | Run notebooks 01 → 10 in order, then launch `app.py` |

---

## 🧾 Cleaned Dataset Column Reference

| Column | Type | Notes |
|--------|------|-------|
| `talk_id` | int | Unique talk identifier |
| `title` | text | Cleaned, lowercase |
| `speaker` | text | Speaker name (original case) |
| `speaker_occupation` | text | Cleaned; `"unknown"` when missing |
| `description` | text | Cleaned summary |
| `tags` | text | Comma-separated, lowercased, deduplicated |
| `transcript` | text | Cleaned full transcript |
| `url` | text | Original TED talk URL |
| `views` | int | View count (skewed) |
| `duration` | int | Seconds |
| `published_date` | date | Original publication date |
| `event` | text | TED / TEDx event name |
| `transcript_word_count` | int | Word count of cleaned transcript |
| `is_short_transcript` | bool | `True` when < 50 words (10 talks) |
| `combined_text` | text | Plain join: title + tags + description + transcript |
| `combined_text_prefixed` | text | Field-prefixed join used by the Task 4 baseline |

---

## 🔁 Regeneration Instructions

### 1. Ensure the raw data exists

Place the original Kaggle file at:

```text
data/raw/ted_talks_en.csv
```

### 2. Run the notebooks in order

```bash
jupyter nbconvert --execute notebooks/01_data_exploration.ipynb --to notebook --inplace
jupyter nbconvert --execute notebooks/02_eda_data_quality.ipynb --to notebook --inplace
jupyter nbconvert --execute notebooks/03_data_cleaning_preprocessing.ipynb --to notebook --inplace
jupyter nbconvert --execute notebooks/04_tfidf_vectorization.ipynb --to notebook --inplace
jupyter nbconvert --execute notebooks/05_content_based_recommendation.ipynb --to notebook --inplace
jupyter nbconvert --execute notebooks/06_feature_selection_evaluation.ipynb --to notebook --inplace
jupyter nbconvert --execute notebooks/07_user_interaction_data.ipynb.ipynb --to notebook --inplace
jupyter nbconvert --execute notebooks/08_collaborative_filtering.ipynb --to notebook --inplace
jupyter nbconvert --execute notebooks/09_hybrid_recommendation.ipynb --to notebook --inplace
jupyter nbconvert --execute notebooks/10_model_evaluation.ipynb --to notebook --inplace
jupyter nbconvert --execute notebooks/markdown-to-pdf.ipynb --to notebook --inplace
```

Or open each notebook in Jupyter/VS Code and **Run All** cells sequentially.

### 3. Minimum path to the running app

If `data/raw/ted_talks_selected.csv` is already present, you can skip notebook 01:

```text
03 → 06 → 07 → 08
```

Notebook 06 only needs `ted_talks_cleaned.csv`; notebooks 09/10 are only needed to reproduce the hybrid checks and the evaluation numbers (the app can run from 06 + 08 artifacts alone).

### 4. Launch the app

```bash
streamlit run app.py
```

### 5. PDF reports

Every report in `reports/*.md` is exported by `notebooks/markdown-to-pdf.ipynb`:

```bash
jupyter nbconvert --execute notebooks/markdown-to-pdf.ipynb --to notebook --inplace
```

The notebook installs `markdown-pdf` itself (`%pip install markdown-pdf`) and writes one PDF per report to `reports/pdf/`. No external `pandoc` or LaTeX installation is required.

---

## 🗂️ Interaction & CF Data (Tasks 7–8)

| File | Produced by | Used by | Description |
|------|-------------|---------|-------------|
| `data/interaction/user_interactions.csv` | Notebook 07 | 08, 09, 10, app | **Simulated** ratings: `user_id`, `talk_id`, `rating`, `liked`, `saved`, `watch_pct`, `timestamp` |
| `data/processed/cf_model.joblib` | Notebook 08 | 09, 10, app | `user_item` (500 × 200), `user_means` (500,), `sim_df` (500 × 500), `k = 20` |
| User–item matrix | Notebooks 07/08 (in memory) | Notebook 08 | Users × talks, values = ratings, missing = no interaction |
| User similarity matrix | Notebook 08 (in memory) | `recommend_for_user()` | Mean-centred cosine similarity between users |
| `user_item_matrix.pkl`, `user_similarity_matrix.pkl` | Legacy 50-user draft | — | Stale; superseded by `cf_model.joblib` |

> Task 7 data is **simulated for learning purposes** and must be labelled as such. Full details: [`../interaction/interaction_data.md`](../interaction/interaction_data.md).

---

## 📝 Notes

- **Do not commit** the CSV/NPY/NPZ/JOBLIB files in this folder — most exceed 100 MB.
- `data/processed/` is excluded in `.gitignore`; only `processed_data.md` is meant to be committed.
- `data/interaction/user_interactions.csv` **is** committed (398 KB) because notebooks 08–10 and the app need it; its documentation is `interaction_data.md`.
- Raw data in `data/raw/` is small enough to commit.
- File sizes are approximate and use decimal MB.
- Notebook 01 writes to `data/raw/`; notebook 02 writes no files; notebooks 03, 04, 06 and 08 write artifacts to `data/processed/`; notebook 07 writes to `data/interaction/`; notebooks 09–10 write only when an artifact is missing; the app writes nothing.
- Each task has a written report in `reports/task_XX_observations.md`; PDFs are generated into `reports/pdf/` by `notebooks/markdown-to-pdf.ipynb`.
- `cosine_sim*.npy` files are dense `float64` (128 MB each). If disk size becomes an issue, they can be recomputed on demand from the corresponding `tfidf_matrix*.npz`.
- The Exp3 artifacts are the **final** ones. The non-suffixed artifacts are the Task 4 baseline and are intentionally retained for comparison.
- `cf_model.joblib` may fail to unpickle across pandas versions; notebooks 09/10 and the app rebuild it from `user_interactions.csv` when that happens.
