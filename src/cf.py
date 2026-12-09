"""Mean-centered user-based CF (Task 08 logic, reusable)."""
import numpy as np
import pandas as pd


def recommend_cf(user_id: str, talks: pd.DataFrame, cf_model: dict,
                 top_n: int = 10):
    """Returns DataFrame[talk_id,title,cf_score,n_raters] or None."""
    user_item = cf_model["user_item"]
    user_means = cf_model["user_means"]
    sim_df = cf_model["sim_df"]
    k = int(cf_model.get("k", 20))

    if user_id not in user_item.index:
        return None
    user_r = user_item.loc[user_id]
    if user_r.dropna().empty:
        return None

    centered = user_item.sub(user_means, axis=0).fillna(0.0)
    sims = sim_df.loc[user_id].drop(user_id)
    nbrs = sims.sort_values(ascending=False).head(k)
    nbr_ids, nbr_w = nbrs.index, nbrs.values

    nbr_centered = centered.loc[nbr_ids]
    cand = user_r.isna()
    nbr_has = user_item.loc[nbr_ids].notna()
    target_mean = float(user_means[user_id])

    rows = []
    for tid in user_item.columns:
        if not cand[tid]:
            continue
        rated = nbr_has[tid]
        if not rated.any():
            continue
        w = nbr_w[rated.values]
        denom = np.abs(w).sum()
        if denom <= 0:
            continue
        dev = np.dot(w, nbr_centered.loc[rated, tid].values) / denom
        pred = float(np.clip(target_mean + dev, 1.0, 5.0))
        rows.append((tid, pred, int(rated.sum())))

    if not rows:
        return None

    df = pd.DataFrame(rows, columns=["talk_id", "cf_score", "n_raters"])
    df = df.sort_values(["cf_score", "n_raters"], ascending=[False, False]).head(top_n)
    df = df.merge(talks[["talk_id", "title"]], on="talk_id", how="left")
    df["cf_score"] = df["cf_score"].round(4)
    return df[["talk_id", "title", "cf_score", "n_raters"]].reset_index(drop=True)