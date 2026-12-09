# Streamlit Deployment Guide

This guide explains how to host the TED Talks Recommender on **Streamlit Community Cloud**, using **Hugging Face Datasets** as remote storage for the large data artifacts.

> **Reference deployment:** [ted-talks-recommendation.streamlit.app](https://ted-talks-recommendation.streamlit.app/) — deployed from [balabhadra3141/TED-TALK-RECOMMENDATION-SYSTEM](https://github.com/balabhadra3141/TED-TALK-RECOMMENDATION-SYSTEM).

## Prerequisites
- A GitHub account (code pushed to a **public** repository).
- A [Hugging Face](https://huggingface.co/) account.
- The generated artifacts locally in `data/processed/` and `data/interaction/`.

---

## Step 1: Upload Data to Hugging Face
Streamlit Cloud has file-size limits and slow cold boots if you push 600MB+ of matrices. We host only the necessary artifacts on Hugging Face and download them at runtime.

1. Create a new **Dataset** repository on Hugging Face (e.g., `YOUR_USERNAME/ted-talks-artifacts`). Make it **public**.
2. Authenticate locally:
   ```bash
   pip install -U "huggingface_hub[cli]"
   hf auth login
   ```
3. From your project root, upload the folders:
   ```bash
   hf upload YOUR_USERNAME/ted-talks-artifacts interaction interaction --repo-type=dataset
   hf upload YOUR_USERNAME/ted-talks-artifacts processed processed --repo-type=dataset
   ```
   *Alternatively, run `upload-dataset-to-HF.ipynb` which does this programmatically.*

4. Update `HF_REPO_ID` in `src/loaders.py`:
   ```python
   HF_REPO_ID = "YOUR_USERNAME/ted-talks-artifacts"
   ```
   *(If you reuse the pre-built repo, use `balabhadra/ted-talks-artifacts`.)*

> **Note:** Only the 5 essential files are downloaded at runtime: `ted_talks_cleaned.csv`, `tfidf_matrix_exp3.npz`, `tfidf_vectorizer_exp3.joblib`, `cf_model.joblib`, `user_interactions.csv`. The 128MB `cosine_sim_exp3.npy` and the 165MB audit CSV are intentionally excluded - the cosine similarity is rebuilt in-memory on first load.

---

## Step 2: Push Code to GitHub
The repository must be **public** so Streamlit Cloud can clone it.

1. Ensure `data/processed/` and `data/interaction/` are in `.gitignore` (they are large; HF is the source of truth).
2. Ensure `requirements.txt` includes `huggingface_hub>=0.20.0`.
3. Commit and push:
   ```bash
   git add .
   git commit -m "Deploy to Streamlit"
   git push origin main
   ```

---

## Step 3: Deploy on Streamlit Community Cloud
1. Go to **[share.streamlit.io](https://share.streamlit.io/)** and log in with GitHub.
2. Click **"New app"**.
3. Select:
   - **Repository:** `YOUR_USERNAME/ted-talks-recommender`
   - **Branch:** `main`
   - **Main file path:** `app.py`
4. Click **"Deploy"**.

### What happens on the cloud
- Streamlit clones the repo and installs `requirements.txt`.
- On the first run, `ensure_artifacts()` in `src/loaders.py` detects the missing local files and downloads only the 5 essential ones from Hugging Face (~15MB total).
- The app becomes interactive in seconds.

---

## Troubleshooting

| Problem | Fix |
|---|---|
| **`FileNotFoundError` on startup** | The Hugging Face dataset repo must be **public**, and `HF_REPO_ID` in `src/loaders.py` must match exactly. |
| **`cf_model.joblib` unpickle warning** | Handled automatically - the app rebuilds the CF model from `user_interactions.csv`. |
| **Slow first load** | Only the 5 files are downloaded, ~15MB. If you see a spinner mentioning `cosine_sim_exp3.npy`, you haven't applied the latest `src/loaders.py`. |
| **Local dev unaffected** | If files already exist in `data/processed/`, `ensure_artifacts()` is a no-op. |
