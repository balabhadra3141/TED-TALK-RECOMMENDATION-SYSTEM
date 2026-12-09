"""Confidence-weighted hybrid (Task 09 logic)."""
import numpy as np
import pandas as pd
from .cb import recommend_cb
from .cf import recommend_cf


def _minmax(s: pd.Series) -> pd.Series:
    if s.empty:
        return s
    lo, hi = s.min(), s.max()
    if hi - lo < 1e-12:
        return pd.Series(np.ones(len(s)), index=s.index)
    return (s - lo) / (hi - lo)


def recommend_hybrid(user_id: str, seed_title: str, alpha: float,
                     talks: pd.DataFrame, cos: np.ndarray, cf_model: dict,
                     top_n: int = 10, pool: int = 20):
    """Returns (cb_df, cf_df, hybrid_df, error_or_None)."""
    if user_id not in cf_model["user_item"].index:
        return None, None, None, f"Unknown user_id: {user_id!r}"

    resolved, cb, suggestion = recommend_cb(seed_title, talks, cos, top_n=pool)
    if cb is None:
        short_seed = (seed_title if len(seed_title) <= 70
                      else seed_title[:70].rstrip() + "…")
        msg = (f"Seed talk {short_seed!r} not found."
               + (f" Did you mean {suggestion!r}?" if suggestion else ""))
        return None, None, None, msg

    cf = recommend_cf(user_id, talks, cf_model, top_n=pool)
    if cf is None:
        return None, None, None, f"User {user_id!r} has no CF-usable history."

    rated = set(cf_model["user_item"].loc[user_id].dropna().index)
    cb = cb[~cb["talk_id"].isin(rated)].copy()
    cf = cf[~cf["talk_id"].isin(rated)].copy()
    if cb.empty and cf.empty:
        return None, None, None, "No unseen candidates to recommend."

    cb["cb_norm"] = _minmax(cb["cb_score"])
    cf["cf_norm"] = _minmax(cf["cf_score"])
    cf["cf_conf"] = np.minimum(cf["n_raters"] / 5.0, 1.0)

    merged = pd.merge(
        cb[["talk_id", "title", "cb_score", "cb_norm"]],
        cf[["talk_id", "title", "cf_score", "cf_norm", "cf_conf"]],
        on="talk_id", how="outer", suffixes=("", "_cf"),
    )
    merged["title"] = merged["title"].fillna(merged["title_cf"])
    merged = merged.drop(columns=["title_cf"])
    merged["cb_norm"] = merged["cb_norm"].fillna(0.0)
    merged["cf_norm"] = merged["cf_norm"].fillna(0.0)
    merged["cf_conf"] = merged["cf_conf"].fillna(0.0)

    merged["hybrid_score"] = (alpha * merged["cb_norm"]
                              + (1 - alpha) * merged["cf_norm"] * merged["cf_conf"])

    merged = merged.sort_values("hybrid_score", ascending=False).head(top_n).reset_index(drop=True)
    merged.insert(0, "Rank", range(1, len(merged) + 1))
    merged["hybrid_score"] = merged["hybrid_score"].round(4)
    return cb, cf, merged, None