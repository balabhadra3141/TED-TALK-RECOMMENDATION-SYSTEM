"""Cached artefact loading for the Streamlit app."""
from pathlib import Path
import numpy as np
import pandas as pd
import joblib
import streamlit as st
from scipy.sparse import load_npz
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

ROOT = Path(__file__).resolve().parent.parent
PROCESSED = ROOT / "data" / "processed"
INTERACTION = ROOT / "data" / "interaction"


@st.cache_data(show_spinner="Loading talks...")
def load_talks() -> pd.DataFrame:
    df = pd.read_csv(PROCESSED / "ted_talks_cleaned.csv").reset_index(drop=True)
    return df


@st.cache_resource(show_spinner="Loading content-based artefacts...")
def load_cb():
    """Returns (vectorizer, tfidf_matrix, cosine_sim_matrix, df_aligned)."""
    tfidf_path = PROCESSED / "tfidf_matrix_exp3.npz"
    cos_path = PROCESSED / "cosine_sim_exp3.npy"
    vec_path = PROCESSED / "tfidf_vectorizer_exp3.joblib"

    df = load_talks()

    if tfidf_path.exists() and cos_path.exists() and vec_path.exists():
        tfidf = load_npz(tfidf_path)
        cos = np.load(cos_path)
        vec = joblib.load(vec_path)
    else:
        vec = TfidfVectorizer(stop_words="english", ngram_range=(1, 2),
                              min_df=2, max_df=0.9)
        combined = (df["title"].fillna("") + " " +
                    df["description"].fillna("") + " " +
                    df["tags"].fillna("").str.replace(",", " ", regex=False))
        tfidf = vec.fit_transform(combined)
        cos = cosine_similarity(tfidf, dense_output=True)
        np.fill_diagonal(cos, 0.0)
    return vec, tfidf, cos, df


@st.cache_resource(show_spinner="Loading CF model...")
def load_cf():
    """Returns dict: user_item, user_means, sim_df, k."""
    path = PROCESSED / "cf_model.joblib"
    if path.exists():
        try:
            return joblib.load(path)
        except Exception as exc:  # noqa: BLE001
            # e.g. NotImplementedError when unpickling pandas StringDtype
            # (storage='python') arrays saved with a different pandas version.
            st.warning(
                "cf_model.joblib failed to unpickle "
                f"({type(exc).__name__}: {exc}); "
                "rebuilding from user_interactions.csv ..."
            )

    interactions = pd.read_csv(INTERACTION / "user_interactions.csv")
    user_item = interactions.pivot_table(
        index="user_id", columns="talk_id", values="rating", aggfunc="mean")
    user_means = user_item.mean(axis=1)
    centered = user_item.sub(user_means, axis=0).fillna(0.0)
    sim = cosine_similarity(centered.values, dense_output=True)
    np.fill_diagonal(sim, 0.0)
    sim_df = pd.DataFrame(sim, index=user_item.index, columns=user_item.index)
    return {"user_item": user_item, "user_means": user_means,
            "sim_df": sim_df, "k": 20}


@st.cache_data(show_spinner=False)
def load_tid_to_idx() -> dict:
    """talk_id -> row index in df (same order as tfidf_matrix)."""
    df = load_talks()
    return {int(t): i for i, t in enumerate(df["talk_id"])}