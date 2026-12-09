"""Rendering helpers."""
import html

import pandas as pd
import streamlit as st


def _clean(value, default=""):
    """Return a string-safe value, mapping NaN/None to a default."""
    if value is None:
        return default
    try:
        if pd.isna(value):
            return default
    except (TypeError, ValueError):
        pass
    return value


def _truncate(text, limit=250):
    """Collapse whitespace and truncate with an ellipsis."""
    text = " ".join(str(text).split())
    if len(text) <= limit:
        return text
    return text[:limit].rstrip() + "…"


def _pills_html(tags):
    """Build minimalist HTML pills from comma-separated tags."""
    items = [t.strip() for t in str(tags).split(",") if t.strip()]
    return "".join(
        f"<span class='ted-pill'>{html.escape(t)}</span>" for t in items
    )


def _score_block(label, value):
    """Small stacked metric used inside the card's side column."""
    return (
        "<div class='ted-score'>"
        f"<div class='ted-score-label'>{label}</div>"
        f"<div class='ted-score-value'>{value}</div>"
        "</div>"
    )


def talk_card(row, talks, *, show_cb=False, show_cf=False,
              show_hybrid=False):
    meta = talks[talks["talk_id"] == row["talk_id"]].iloc[0]
    title = _clean(row.get("title"), meta["title"])

    rank = row.get("Rank", "")
    rank_html = ""
    if rank not in (None, "") and not pd.isna(rank):
        rank_html = f"<span class='ted-rank'>{int(rank)}</span>"

    speaker = _clean(meta.get("speaker"))
    occupation = _clean(meta.get("speaker_occupation"))
    meta_line = " · ".join(part for part in (speaker, occupation) if part)

    desc = _truncate(_clean(meta.get("description")))
    pills = _pills_html(_clean(meta.get("tags")))
    url = html.escape(str(meta.get("url", "")), quote=True)

    scores = []
    if show_cb:
        scores.append(_score_block("CB score", f"{row.get('cb_score', 0):.4f}"))
    if show_cf:
        scores.append(_score_block("CF score", f"{row.get('cf_score', 0):.3f}"))
        scores.append(
            f"<div class='ted-nraters'>n_raters: {row.get('n_raters', 0)}</div>"
        )
    if show_hybrid:
        scores.append(
            _score_block("Hybrid", f"{row.get('hybrid_score', 0):.4f}")
        )

    st.markdown(
        "<div class='ted-card'>"
        "<div class='ted-card-main'>"
        f"<div class='ted-card-title'>{rank_html}{html.escape(str(title))}</div>"
        f"<div class='ted-card-meta'>🎤 {html.escape(meta_line)}</div>"
        f"<div class='ted-card-desc'>{html.escape(desc)}</div>"
        f"<div class='ted-pills'>{pills}</div>"
        "</div>"
        "<div class='ted-card-side'>"
        f"{''.join(scores)}"
        f"<a class='ted-link' href='{url}' target='_blank' "
        "rel='noopener noreferrer'>Open on TED</a>"
        "</div>"
        "</div>",
        unsafe_allow_html=True,
    )


def suggest_cold_start(df):
    """Pick top 10 popular talks as a fallback."""
    return df.sort_values("views", ascending=False).head(10)
