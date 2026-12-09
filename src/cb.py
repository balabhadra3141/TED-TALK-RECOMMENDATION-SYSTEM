"""Content-based recommendation (Exp3 pipeline)."""
import difflib
import numpy as np
import pandas as pd


def resolve_title(seed: str, df: pd.DataFrame):
    """Return (idx, resolved_title) or (None, suggestion_or_None)."""
    if not seed or not seed.strip():
        return None, None
    q = seed.strip().lower()
    titles_lower = df["title"].str.lower()

    matches = df.index[titles_lower == q].tolist()
    if matches:
        return matches[0], df.loc[matches[0], "title"]

    partial = df.index[titles_lower.str.contains(q, regex=False, na=False)].tolist()
    if len(partial) == 1:
        return partial[0], df.loc[partial[0], "title"]
    if len(partial) > 1:
        best = difflib.get_close_matches(seed, df.loc[partial, "title"].tolist(),
                                         n=1, cutoff=0.0)
        if best:
            idx = df.index[df["title"] == best[0]].tolist()[0]
            return idx, df.loc[idx, "title"]

    sug = difflib.get_close_matches(seed, df["title"].tolist(), n=1, cutoff=0.5)
    return None, (sug[0] if sug else None)


def recommend_cb(seed_title: str, df: pd.DataFrame, cos: np.ndarray,
                 top_n: int = 10):
    """Returns (resolved_seed, DataFrame[talk_id,title,cb_score], suggestion)."""
    idx, resolved = resolve_title(seed_title, df)
    if idx is None:
        return None, None, resolved  # resolved may be a suggestion or None
    scores = cos[idx]
    top = [i for i in scores.argsort()[::-1] if i != idx][:top_n]
    out = pd.DataFrame({
        "talk_id":  df.loc[top, "talk_id"].astype(int).values,
        "title":    df.loc[top, "title"].values,
        "cb_score": [round(float(scores[i]), 4) for i in top],
    })
    return resolved, out, None


def build_profile_vector_from_ratings(rated_talks, tfidf, tid_to_idx):
    """
    Average TF-IDF rows of talks the user rated >= 4.
    Fallback: top-rated talk if none qualify.
    Returns L2-normalized 1-D numpy array, or None.
    """
    liked = [tid for tid, r in rated_talks.items() if r >= 4]
    if not liked:
        liked = [max(rated_talks, key=rated_talks.get)]
    idx = [tid_to_idx[t] for t in liked if t in tid_to_idx]
    if not idx:
        return None
    profile = np.asarray(tfidf[idx].mean(axis=0)).ravel()
    norm = np.linalg.norm(profile)
    return profile / norm if norm > 0 else None


def recommend_from_profile(profile_vec, df, tfidf, top_n=10,
                            exclude_tids=None):
    """
    Cosine score all talks against a profile vector.
    Returns DataFrame[talk_id, title, cb_score].
    """
    if profile_vec is None:
        return None
    scores = np.asarray(tfidf @ profile_vec).ravel()
    order = scores.argsort()[::-1]
    exclude_tids = set(exclude_tids or [])
    rows = []
    for i in order:
        tid = int(df.loc[i, "talk_id"])
        if tid in exclude_tids:
            continue
        rows.append({
            "talk_id":  tid,
            "title":    df.loc[i, "title"],
            "cb_score": round(float(scores[i]), 4),
        })
        if len(rows) >= top_n:
            break
    return pd.DataFrame(rows)


def sample_random_talks(df, n=10, seed=None):
    """Return n random talks (talk_id, title) for onboarding."""
    return df[["talk_id", "title"]].sample(n=min(n, len(df)),
                                            random_state=seed).reset_index(drop=True)