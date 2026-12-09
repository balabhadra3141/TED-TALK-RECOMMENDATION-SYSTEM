"""Cached artefact loading for the Streamlit app with Hugging Face fallback."""
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
import streamlit as st
from huggingface_hub import hf_hub_download
from scipy.sparse import load_npz
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# ---- Paths ----
ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
PROCESSED = DATA_DIR / "processed"
INTERACTION = DATA_DIR / "interaction"

# ---- Hugging Face Config ----
HF_REPO_ID = "balabhadra/ted-talks-artifacts"

REQUIRED_ARTIFACTS = {
    "processed": [
        "ted_talks_cleaned.csv",
        "tfidf_matrix_exp3.npz",
        "cosine_sim_exp3.npy",
        "tfidf_vectorizer_exp3.joblib",
        "cf_model.joblib",
    ],
    "interaction": [
        "user_interactions.csv",
    ],
}


def _ensure_file(local_dir: Path, repo_subdir: str, filename: str) -> None:
    """Download one file from Hugging Face Hub if missing locally."""
    local_path = local_dir / filename
    if local_path.exists():
        return

    local_dir.mkdir(parents=True, exist_ok=True)
    hf_hub_download(
        repo_id=HF_REPO_ID,
        filename=f"{repo_subdir}/{filename}",
        repo_type="dataset",
        local_dir=DATA_DIR,
    )


@st.cache_resource(show_spinner="Checking and downloading model artifacts...")
def ensure_artifacts() -> bool:
    """Verify local artifacts exist; download missing ones from Hugging Face."""
    for subdir, files in REQUIRED_ARTIFACTS.items():
        local_dir = PROCESSED if subdir == "processed" else INTERACTION
        for fname in files:
            _ensure_file(local_dir, subdir, fname)
    return True


# ---- Loaders ----

@st.cache_data(show_spinner="Loading talks...")
def load_talks() -> pd.DataFrame:
    ensure_artifacts()
    return pd.read_csv(PROCESSED / "ted_talks_cleaned.csv").reset_index(drop=True)


@st.cache_resource(show_spinner="Loading content-based artefacts...")
def load_cb():
    """Returns (vectorizer, tfidf_matrix, cosine_sim_matrix, df_aligned)."""
    ensure_artifacts()
    tfidf_path = PROCESSED / "tfidf_matrix_exp3.npz"
    cos_path = PROCESSED / "cosine_sim_exp3.npy"
    vec_path = PROCESSED / "tfidf_vectorizer_exp3.joblib"

    df = load_talks()

    if tfidf_path.exists() and cos_path.exists() and vec_path.exists():
        tfidf = load_npz(tfidf_path)
        cos = np.load(cos_path)
        vec = joblib.load(vec_path)
    else:
        vec = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2),
            min_df=2,
            max_df=0.9,
        )
        combined = (
            df["title"].fillna("")
            + " "
            + df["description"].fillna("")
            + " "
            + df["tags"].fillna("").str.replace(",", " ", regex=False)
        )
        tfidf = vec.fit_transform(combined)
        cos = cosine_similarity(tfidf, dense_output=True)
        np.fill_diagonal(cos, 0.0)

    return vec, tfidf, cos, df


@st.cache_resource(show_spinner="Loading CF model...")
def load_cf() -> dict:
    """Returns dict: user_item, user_means, sim_df, k."""
    ensure_artifacts()
    path = PROCESSED / "cf_model.joblib"
    if path.exists():
        try:
            return joblib.load(path)
        except Exception as exc:  # noqa: BLE001
            st.warning(
                "cf_model.joblib failed to unpickle "
                f"({type(exc).__name__}: {exc}); "
                "rebuilding from user_interactions.csv..."
            )

    interactions = pd.read_csv(INTERACTION / "user_interactions.csv")
    user_item = interactions.pivot_table(
        index="user_id", columns="talk_id", values="rating", aggfunc="mean"
    )
    user_means = user_item.mean(axis=1)
    centered = user_item.sub(user_means, axis=0).fillna(0.0)
    sim = cosine_similarity(centered.values, dense_output=True)
    np.fill_diagonal(sim, 0.0)
    sim_df = pd.DataFrame(sim, index=user_item.index, columns=user_item.index)
    return {
        "user_item": user_item,
        "user_means": user_means,
        "sim_df": sim_df,
        "k": 20,
    }


@st.cache_data(show_spinner=False)
def load_tid_to_idx() -> dict:
    """talk_id -> row index in df (same order as tfidf_matrix)."""
    df = load_talks()
    return {int(t): i for i, t in enumerate(df["talk_id"])}