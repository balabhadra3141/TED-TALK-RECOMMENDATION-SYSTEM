# Task 12 - Testing, Documentation and Final Deployment

## Objective

Validate the completed TED Talks Recommendation System end to end, harden the Streamlit application against invalid and unusual input, confirm that the UI is correctly wired to the Content-Based, Collaborative Filtering, Hybrid and Personalized models, fix the defects found, finalise the project documentation, and prepare the application for deployment and final demonstration.

## Setup / Inputs

| Item | Value |
|---|---|
| Entry point | `app.py` — 4 sidebar modes |
| Runtime | Python 3.11.9 (Windows 11) |
| Streamlit | 1.68.0 (`requirements.txt` pins `streamlit>=1.36`) |
| Data stack | pandas 3.1.2, NumPy 2.4.6, scikit-learn 1.9.1, SciPy 1.17.1 |
| Test harness | `streamlit.testing.v1.AppTest` (headless script execution) |
| Catalogue | `data/processed/ted_talks_cleaned.csv` — 4,005 × 16 |
| CB artefacts | `tfidf_matrix_exp3.npz` (4,005 × 23,643), `cosine_sim_exp3.npy` (4,005 × 4,005), `tfidf_vectorizer_exp3.joblib` |
| CF bundle | `cf_model.joblib` — 500 users × 200 talks, `k = 20` |
| Interactions | `data/interaction/user_interactions.csv` — 9,778 ratings (90.22% sparse) |
| Repository | `https://github.com/springboardmentor098/TED-TALK-RECOMMENDATION-SYSTEM` |
| Local deployment | `streamlit run app.py` → `http://localhost:8501` |

## What was done

1. Drove the whole application headlessly with `AppTest`, exercising all four modes and every input path instead of only the happy path.
2. Tested five simulated users at the model level (`recommend_cf`) and three through the UI to confirm recommendations are personalised and valid.
3. Tested valid, partial, mixed-case, misspelled, unknown, whitespace-only, over-long and HTML/special-character input.
4. Verified the Streamlit ↔ model integration for CB ranking, CF scoring, confidence-weighted hybrid fusion, the α slider extremes and the rate-10 profile builder.
5. Fixed three usability defects uncovered by the tests without changing any ranking or model logic.
6. Finalised the documentation set: root `README.md`, twelve task reports, the PDF build and both data documentation files.
7. Prepared the deployment package and documented the hosting path and its remaining constraint.

## End-to-End Test Matrix

Every scenario below was executed through `AppTest` in a single automated run; `PASS` means the expected UI state appeared **and** no uncaught exception was raised.

| Area | Check | Observed behaviour | Status |
|---|---|---|---|
| Home | First load | Hero banner + 4 stat tiles (4,005 talks · 23,643 terms · 500 users · 200 CF talks) | PASS |
| Content-based | Idle state | Info: "Type a talk title above to get started." | PASS |
| Content-based | Valid seed | `averting the climate crisis` → seed confirmation + 5 ranked cards | PASS |
| Content-based | Partial title | `schools` → resolves to "do schools kill creativity", 5 cards | PASS |
| Content-based | Mixed case | Uppercase seed resolves identically, 5 cards | PASS |
| Content-based | Typo | `do schools kil creativity` → error + "Did you mean …?" suggestion | PASS |
| Content-based | Unknown title | Random string → error message, no crash | PASS |
| Content-based | Whitespace-only | Treated as empty → info message (fixed in this task) | PASS |
| Content-based | Over-long input (1,400 chars) | Error message truncated to 70 characters (fixed in this task) | PASS |
| Content-based | HTML / special characters | Escaped by `html.escape`; no markup injection | PASS |
| Content-based | `top_n = 1` / `20` | 1 card / 20 cards | PASS |
| Hybrid | Idle state | Info: "Enter a seed talk to start." | PASS |
| Hybrid | Valid seed | 3 tabs — Content (CB), Collaborative (CF), Hybrid — 5 + 5 + 5 cards | PASS |
| Hybrid | α = 0.0 / 0.5 / 1.0 | 15 cards at every extreme; ranking shifts from CF to CB as α rises | PASS |
| Hybrid | `top_n = 2` | 2 + 2 + 2 cards, ranks restart at 1 per tab | PASS |
| Hybrid | Users `U0001`, `U0124`, `U0500` | Same layout, different scores and titles per user | PASS |
| Hybrid | Invalid seed | Error + suggestion ("Did you mean 'how bacteria talk'?") | PASS |
| Hybrid | User selector | All 500 simulated users available | PASS |
| Personalized | Idle state | 10 rating sliders + "🔄 Regenerate talks" | PASS |
| Personalized | Submit ratings | "You've rated 10 talks." + 10 ranked cards | PASS |
| Personalized | Clear ratings | Cards removed, onboarding reset to 10 sliders | PASS |
| Model API | Unknown `user_id` | `recommend_cf` returns `None` → app shows popularity fallback | PASS |

**Aggregate: 22/22 scenarios passed with zero uncaught exceptions.**

## Recommendation Correctness

CF output was validated for five users directly against `cf_model.joblib` (500 users × 200 talks, 9,778 ratings):

| User | Ratings in profile | Recommendations | Already-rated in results | Score range |
|---|---:|---:|---:|---|
| U0001 | 15 | 10 | 0 | 3.0368 – 3.6303 |
| U0007 | 21 | 10 | 0 | 3.5690 – 4.5627 |
| U0123 | 20 | 10 | 0 | 3.4659 – 4.7071 |
| U0250 | 17 | 10 | 0 | 3.3882 – 3.8986 |
| U0499 | 16 | 10 | 0 | 3.6532 – 4.2206 |

Additional invariants checked:

- Every user received 10 unique recommendations; no previously rated talk reappeared.
- All predicted scores stayed inside the valid rating range **[1, 5]** after clipping.
- Every returned `talk_id` merged to a real title in the catalogue (0 nulls).
- Coupling between the seed and the results is correct: `do schools kill creativity` returns education talks, while `averting the climate crisis` returns climate talks.
- The hybrid blend behaves as specified — at α = 1.0 the top result is the strongest CB neighbour, at α = 0.0 the CF prediction dominates.

## Integration Checks

| Integration | Verification |
|---|---|
| Talks catalogue | 4,005 rows loaded once via `@st.cache_data`; `talk_id` unique, titles non-null |
| CB engine | Exp3 matrix and similarity matrix loaded via `@st.cache_resource`; seed excluded; scores shown to 4 dp |
| CF engine | 500 × 200 user-item matrix, per-user means, `k = 20`; scores shown to 3 dp with `n_raters` |
| Hybrid engine | Confidence-weighted fusion `α · CB_norm + (1 − α) · CF_norm · min(n_raters/5, 1)`; rated talks removed before normalisation |
| Personalized flow | Ratings stored in `st.session_state`; TF-IDF profile built from talks rated ≥ 4; 10 recommendations returned |
| Fallbacks | Unknown user → popularity top-10; corrupt/mismatched `cf_model.joblib` → rebuild from `user_interactions.csv` via `try/except` |
| Server boot | Headless `streamlit run app.py` returned HTTP 200 and `/_stcore/health` = `ok` |

## Defects found and fixed

| # | Defect | Root cause | Fix |
|---|---|---|---|
| 1 | "Number of recommendations" only affected the Hybrid tab; the CB and CF tabs always rendered 20 cards each | `recommend_hybrid` builds 20-item candidate pools per model, and the tabs rendered those frames in full | Apply `cb.head(top_n)` / `cf.head(top_n)` before ranking, so all three tabs honour the slider (5 + 5 + 5 at the default) |
| 2 | Whitespace-only seed produced "Talk not found: '   '" instead of the empty state | `if seed:` is truthy for spaces | Strip the input and route blank input to the info message in both Content-based and Hybrid modes |
| 3 | A 1,400-character query was echoed in full inside the error banner | Raw f-string interpolation of the user input | Added `_short()` (70-character ellipsis) in `app.py` and the same truncation in the hybrid not-found message |

All three fixes are display/selection changes; no similarity computation, CF prediction, fusion weight or ranking order was modified. After the fixes the full 22-scenario suite still passes.

## Documentation

| Deliverable | Content |
|---|---|
| `README.md` | Badges, overview, demo output, Mermaid architecture, tech stack, data/artefacts, pipeline Tasks 01–10, Streamlit app Tasks 11–12, installation/run, project tree, report index, roadmap, acknowledgements |
| `reports/task_01…12_observations.md` | One report per task, in a consistent Objective → Setup → What was done → Observations → Limitations → Deliverables format |
| `reports/pdf/*.pdf` | PDF rendering of every report via `notebooks/markdown-to-pdf.ipynb` (`markdown-pdf`) |
| `data/processed/processed_data.md` | Every processed artefact, its shape, purpose and regeneration command |
| `data/interaction/interaction_data.md` | Interaction schema, generation formulas, rating/engagement distributions, evaluation split, limitations |
| `requirements.txt` | pandas, numpy, matplotlib, seaborn, jupyter, scikit-learn, scipy, joblib, `streamlit>=1.36` |
| `.gitignore` | Virtual envs, caches, secrets, OS/editor noise and large generated data (documentation files whitelisted) |

All 24 relative links in `README.md` were programmatically verified to resolve to existing files.

## Deployment

| Step | Status |
|---|---|
| Local execution | **Verified** — `streamlit run app.py` serves the app; health endpoint returns `ok` |
| Dependency manifest | **Complete** — `pip install -r requirements.txt` reproduces the environment |
| Repository | **Ready** — full source, notebooks, reports and documentation committed |
| Hosted deployment | **Prepared, URL pending** — see limitation below |

The intended host is **Streamlit Community Cloud** (main file `app.py`, Python from `requirements.txt`). The blocker is artefact size, not code: `ted_talks_cleaned.csv` (117 MB) and `cosine_sim_exp3.npy` (122 MB) exceed GitHub's 100 MB per-file limit and are deliberately gitignored, so a plain repository clone does not contain the models. Two supported paths:

1. **Git LFS** — track `data/processed/*.csv`, `*.npz`, `*.npy` and `*.joblib` with LFS, then deploy from the repository.
2. **External artefact storage** — upload the artefacts to object storage and add a small download step to `src/loaders.py`.

Until one of these is completed the hosted URL cannot be published; the application itself is fully functional locally and through `AppTest`.

## Observations

- **Testing paid off immediately.** The slider/tab mismatch was invisible in the happy-path check but surfaced once card counts were compared across tabs — proof that counting outputs, not just confirming "no exception", catches real UX bugs.
- **Input hardening is cheap and effective.** Stripping whitespace and truncating the echoed query removed two rough edges without touching model behaviour.
- **The integration is thin by design.** `app.py` only orchestrates inputs, caching and rendering, so all model verification could be done directly against `src/` functions as well as through the UI.
- **Recommendations are consistent across users.** Five different profiles all produced 10 unseen, in-range, correctly titled talks, which confirms the CF path is wired to the real matrix rather than a static list.
- **Documentation now matches the code.** README figures (4,005 talks, 23,643 terms, 500 × 200 interactions, 90.22% sparsity, k = 20, CB P@5 = 0.0397) trace back to the reports and artefacts.
- **Deployment is a packaging problem, not a modelling one.** The app boots cleanly; only the large gitignored artefacts stand between the repository and a public URL.

## Limitations

- **No hosted URL yet.** The published deployment link is pending because the processed artefacts exceed GitHub limits and are not in the repository (solutions documented above).
- **Script-level testing only.** Coverage comes from `AppTest` plus manual interaction; there is no browser automation (Playwright/Selenium) or load testing.
- **Simulated users.** Hybrid mode relies on the 500 synthetic profiles from Task 7; there is no authentication or persistent user store.
- **Session-local ratings.** Personalized ratings reset when the Streamlit session ends.
- **Cross-version artefact risk.** `cf_model.joblib` can fail to unpickle under a different pandas version; the app rebuilds it from CSV, which slows the first load.
- **Conservative fuzzy matching.** Heavily misspelled or very short seeds may return no suggestion.
- **No diversity re-ranking.** Results follow the underlying scores, so near-duplicate talks can appear together.

## Deliverables produced

| File | Role |
|---|---|
| `reports/task_12_observations.md` | This report |
| `reports/pdf/task_12_observations.pdf` | PDF rendering of this report |
| `app.py` | Tested Streamlit application (4 modes; tab-count and input fixes applied) |
| `src/hybrid.py` | Hybrid fusion with truncated not-found messaging |
| `README.md` | Final project documentation with installation, run and deployment guidance |
| `src/`, `notebooks/`, `data/*.md`, `requirements.txt` | Complete, documented source and data pipeline |
| Repository | `github.com/springboardmentor098/TED-TALK-RECOMMENDATION-SYSTEM` |

Run and verify locally with:

```bash
pip install -r requirements.txt
streamlit run app.py
# open http://localhost:8501
```

## Next steps

- Publish the app to Streamlit Community Cloud after hosting the processed artefacts (Git LFS or object storage) and add the public link to the README.
- Add screenshots or a short screen recording of the four modes to the README.
- Add a CI smoke test that runs the `AppTest` suite on every push.
- Optional model work: sentence-embedding similarity, MMR diversity re-ranking, and persistent user profiles.
