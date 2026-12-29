#!/usr/bin/env python
"""
Rebuild the reproducible Calgary tree-planting artifacts from the exported score CSVs.

Inputs  : the per-factor score CSVs produced by the Colab notebook
          (`amenities_score.csv`, `composite_score.csv`, ... one `name` + one score column each).
Outputs : (written next to this script unless --out-dir is given)
          rank_sensitivity.png, score_weighting_sensitivity.png,
          equity_rank_sensitivity.png, equity_score_sensitivity.png,
          all_scores_correlation_heatmap.png,
          calgary_planting_priority_dashboard.html, calgary_tree_dashboard.html,
          calgary_tree_suitability_dashboard.html, Stakeholder_Executive_Summary.html,
          scores_combined.csv, scores_for_dashboard.json

What CANNOT be rebuilt from these CSVs (see README.md):
  - anything map-shaped (composite_score_map.html, equity_score_choropleth_*.png,
    calgary_combined_maps.gif) -> needs community polygon geometry

NOTE: the exported composite_score.csv is the NOTEBOOK's original 7-factor composite
(no canopy_cover). This harness recomputes an 8-factor composite that folds canopy_cover
in -- see WEIGHTS below and README.md ("Why canopy cover is in the composite"). The
notebook value survives as composite_score_notebook_7factor in scores_combined.csv.

EQUITY: the notebook's equity_score.csv is wrong. Its source file lists 38 communities
twice, so the notebook's left join returned 351 rows for 313 communities, and assigning
the result by position gave each community another one's score. equity_score is rebuilt
here from inputs/calgary_equity_scores_by_community.csv -- see rebuild_equity().

CANOPY AND LAND COVER: the notebook's canopy_cover_score.csv and
land_cover_suitability_score.csv are wrong too. Its overlay function returned the mean size
of the patches in a community instead of the area they cover. Both scores are rebuilt here
from inputs/land_measures.csv -- see rebuild_land_scores() and measure_land.py.

TREE HEALTH: the notebook's tree_health_score.csv counts stumps and unassessed trees, which the
City records as 0%, as trees in the worst condition. It is rebuilt here from
inputs/tree_condition.csv -- see rebuild_tree_health() and measure_trees.py.

Dependencies: pandas, numpy, matplotlib  (NOT seaborn -- heatmap is done in pure matplotlib).
The project venv (AnalyticsScout_V2-b_kKsggL) has all of these; just run:
    python build_repro.py
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys

import numpy as np
import pandas as pd

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# --------------------------------------------------------------------------------------
# Config -- ported from the notebook's CONFIG / cells 10, 12, 16, 17, 27
# --------------------------------------------------------------------------------------
# The notebook's original 7-factor weights (canopy_cover_score was not exported when
# these were set). Kept only to verify composite_score.csv against its own formula.
LEGACY_WEIGHTS = {
    "tree_health": 0.20,
    "density_gap": 0.20,
    "priority_zone": 0.15,
    "land_cover_suitability": 0.15,
    "equity": 0.15,
    "amenities": 0.10,
    "moisture": 0.05,
}
LEGACY_FACTOR_TO_COL = {k: f"{k}_score" for k in LEGACY_WEIGHTS}

# Current weights: canopy_cover is folded in by splitting the old density_gap weight
# (0.20) evenly between density_gap and canopy_cover (0.10 each), since both measure
# canopy shortfall from different angles -- one an absolute deficit, the other a gap to
# a target density. Every other weight is unchanged. See README.md for the rationale
# and for what canopy_cover's near-degenerate distribution means for this in practice.
WEIGHTS = {
    "tree_health": 0.20,
    "density_gap": 0.10,
    "canopy_cover": 0.10,
    "priority_zone": 0.15,
    "land_cover_suitability": 0.15,
    "equity": 0.15,
    "amenities": 0.10,
    "moisture": 0.05,
}
FACTOR_TO_COL = {k: f"{k}_score" for k in WEIGHTS}

WEIGHT_VARIATIONS = [0.05, 0.10, 0.15, 0.20, 0.25, 0.30]

# `score_columns` from notebook cell 27. canopy_cover_score is now one of the eight
# weighted factors (see WEIGHTS) as well as a heatmap column.
ALL_SCORE_COLUMNS = [
    "composite_score",
    "canopy_cover_score",
    "equity_score",
    "priority_zone_score",
    "density_gap_score",
    "land_cover_suitability_score",
    "tree_health_score",
    "moisture_score",
    "amenities_score",
]

# priority_zone_score -> priority_class, reverse-engineered from the committed
# calgary_tree_dashboard.html embedded data (High 0.7018-1.0, Medium 0.4066-0.6974,
# Low 0.3340-0.3984). Tune here if the original binning is recovered.
PRIORITY_HIGH_MIN = 0.70
PRIORITY_MEDIUM_MIN = 0.40

# The committed calgary_planting_priority_dashboard.html embeds only communities with
# composite_score >= this cutoff (67 rows, min 0.7003).
PRIORITY_DASHBOARD_MIN_COMPOSITE = 0.70

# Columns embedded in each dashboard's inline data array.
DASHBOARD_BASE_COLS = [
    "name",
    "composite_score",
    "density_gap_score",
    "equity_score",
    "tree_health_score",
    "priority_zone_score",
]
# Correlation matrix embedded in calgary_planting_priority_dashboard.html (const corrData).
# corrData.columns is read dynamically by that shell's JS, so adding canopy_cover_score
# here is safe -- the other dashboards' hardcoded <td> columns are untouched.
PRIORITY_CORR_COLS = [
    "composite_score",
    "density_gap_score",
    "equity_score",
    "tree_health_score",
    "priority_zone_score",
    "canopy_cover_score",
]

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
# The score CSVs live in the repo (repro/inputs/) so the harness runs from a clean clone.
DEFAULT_CSV_DIR = os.path.join(HERE, "inputs")
EQUITY_SOURCE = "calgary_equity_scores_by_community.csv"
LAND_SOURCE = "land_measures.csv"
TREE_SOURCE = "tree_condition.csv"
MIN_RATED_TREES = 30  # fewer than this says too little about a community: "no data"
DEFAULT_DASH_SRC = os.path.join(REPO_ROOT, "media", "datasets")


# --------------------------------------------------------------------------------------
# Load & validate
# --------------------------------------------------------------------------------------
def load_scores(csv_dir: str) -> pd.DataFrame:
    paths = sorted(glob.glob(os.path.join(csv_dir, "*_score.csv")))
    if not paths:
        sys.exit(f"ERROR: no *_score.csv files found in {csv_dir}")
    merged: pd.DataFrame | None = None
    for p in paths:
        d = pd.read_csv(p)
        score_cols = [c for c in d.columns if c != "name"]
        if "name" not in d.columns or len(score_cols) != 1:
            print(f"  ! skipping {os.path.basename(p)} (unexpected columns: {list(d.columns)})")
            continue
        d = d[["name", score_cols[0]]].drop_duplicates(subset="name")
        merged = d if merged is None else merged.merge(d, on="name", how="outer")
        print(f"  loaded {os.path.basename(p):36} ({len(d)} rows)")
    if merged is None:
        sys.exit("ERROR: no usable score CSVs")
    if "composite_score" in merged.columns:
        # This is the notebook's OWN composite (7-factor, no canopy). Preserve it under
        # a distinct name before the harness overwrites `composite_score` with the
        # official 8-factor version -- see compute_official_composite().
        merged = merged.rename(columns={"composite_score": "composite_score_notebook_7factor"})
    return merged


def verify_legacy_composite(df: pd.DataFrame) -> None:
    """Provenance check: does the notebook's own composite_score.csv equal ITS formula
    (7 factors, no canopy)? This does not validate the harness's official composite --
    see compute_official_composite() for that."""
    col = "composite_score_notebook_7factor"
    needed = list(LEGACY_FACTOR_TO_COL.values())
    missing = [c for c in needed if c not in df.columns]
    if missing or col not in df.columns:
        print(f"  ! cannot verify notebook's composite_score.csv -- missing columns: {missing or [col]}")
        return
    recomputed = weighted_composite(df, normalized_weights(LEGACY_WEIGHTS), LEGACY_FACTOR_TO_COL)
    diff = (recomputed - df[col]).abs()
    ok = diff.max() < 1e-9
    print(f"  notebook's composite_score.csv vs its own 7-factor formula: max abs diff = {diff.max():.2e}  -> {'PASS' if ok else 'MISMATCH'}")


def community_key(name: object) -> str:
    return re.sub(r"[^A-Z0-9]", "", str(name).upper())


def rebuild_equity(df: pd.DataFrame, csv_dir: str) -> pd.DataFrame:
    """Replace the notebook's misaligned equity_score with one joined by community name.

    Communities listed twice in the source get the mean of their values. Communities the
    source does not cover stay NaN ("no data") and are scored on the other seven factors.
    The notebook's column survives as equity_score_notebook_misaligned."""
    src = pd.read_csv(os.path.join(csv_dir, EQUITY_SOURCE))
    raw = src.groupby(src["CommunityName"].map(community_key))["AverageEquityScore"].mean()
    keys = df["name"].map(community_key)
    if keys.duplicated().any():
        sys.exit("ERROR: two communities share the same normalized name")
    unknown = sorted(set(raw.index) - set(keys))
    if unknown:
        sys.exit(f"ERROR: equity source names not found among the communities: {unknown}")

    joined = df.assign(_key=keys).merge(
        raw.rename("_equity_raw"), left_on="_key", right_index=True, how="left", validate="one_to_one"
    )
    if len(joined) != len(df) or not joined["name"].tolist() == df["name"].tolist():
        sys.exit("ERROR: the equity join changed the number or order of communities")

    df = df.rename(columns={"equity_score": "equity_score_notebook_misaligned"})
    values = joined["_equity_raw"].to_numpy()
    df["equity_score"] = (values - np.nanmin(values)) / (np.nanmax(values) - np.nanmin(values))
    print(f"  equity rebuilt by name: {df['equity_score'].notna().sum()} communities with data, "
          f"{df['equity_score'].isna().sum()} without")
    return df


def min_max(s: pd.Series) -> pd.Series:
    return (s - s.min()) / (s.max() - s.min())


def rebuild_land_scores(df: pd.DataFrame, csv_dir: str) -> pd.DataFrame:
    """Replace the notebook's canopy and land-cover scores with ones based on area covered.

    First replays the notebook's mistake (mean patch size / community area) and stops if that
    does not give its scores, which shows the measures come from the same layers. The
    notebook's columns survive as <score>_notebook_patch_size."""
    land = pd.read_csv(os.path.join(csv_dir, LAND_SOURCE)).set_index("name")
    if land.index.duplicated().any() or set(land.index) != set(df["name"]):
        sys.exit(f"ERROR: {LAND_SOURCE} and the scores do not cover the same communities")
    land = land.loc[df["name"]].set_axis(df.index)

    df = df.copy()
    for layer, col, invert in (("canopy", "canopy_cover_score", True), ("pervious", "land_cover_suitability_score", False)):
        def score(share):
            scaled = min_max(share.clip(0, 1))
            return 1 - scaled if invert else scaled

        gap = (score(land[f"{layer}_mean_patch_m2"] / land["area_m2"]) - df[col]).abs().max()
        if gap > 0.005:
            sys.exit(f"ERROR: {LAND_SOURCE} does not reproduce the notebook's {col} (off by {gap:.4f})")
        df[f"{col}_notebook_patch_size"] = df[col]
        df[f"{layer}_share"] = land[f"{layer}_m2"] / land["area_m2"]
        df[col] = score(df[f"{layer}_share"])
        print(f"  {col} rebuilt from area covered (notebook's version replayed to within {gap:.4f})")
    return df


def rebuild_tree_health(df: pd.DataFrame, csv_dir: str) -> pd.DataFrame:
    """Replace the notebook's tree_health_score with one based on assessed, living trees.

    Lower mean condition scores higher. Communities with fewer than MIN_RATED_TREES stay NaN
    ("no data"). The notebook's column survives as tree_health_score_notebook."""
    trees = pd.read_csv(os.path.join(csv_dir, TREE_SOURCE)).set_index("name")
    if trees.index.duplicated().any() or set(trees.index) != set(df["name"]):
        sys.exit(f"ERROR: {TREE_SOURCE} and the scores do not cover the same communities")
    trees = trees.loc[df["name"]].set_axis(df.index)
    condition = trees["mean_condition_pct"].where(trees["rated_trees"] >= MIN_RATED_TREES)
    df = df.rename(columns={"tree_health_score": "tree_health_score_notebook"})
    df["rated_trees"] = trees["rated_trees"]
    df["tree_health_score"] = 1 - min_max(condition)
    print(f"  tree health rebuilt: {condition.notna().sum()} communities with data, {condition.isna().sum()} without")
    return df


def compute_official_composite(df: pd.DataFrame) -> pd.DataFrame:
    """The composite this harness reports everywhere downstream: 8 factors, canopy_cover
    folded in per WEIGHTS. Overwrites/creates df['composite_score']."""
    needed = list(FACTOR_TO_COL.values())
    missing = [c for c in needed if c not in df.columns]
    if missing:
        sys.exit(f"ERROR: cannot compute the official composite -- missing factor columns: {missing}")
    df["composite_score"] = weighted_composite(df, normalized_weights(WEIGHTS))
    c = df["composite_score"]
    print(f"  official 8-factor composite (canopy_cover included): mean {c.mean():.4f}  "
          f"min {c.min():.4f}  max {c.max():.4f}")
    return df


# --------------------------------------------------------------------------------------
# Scoring helpers
# --------------------------------------------------------------------------------------
def normalized_weights(weights: dict) -> dict:
    total = sum(weights.values())
    return {k: v / total for k, v in weights.items()}


def weighted_composite(df: pd.DataFrame, wn: dict, factor_to_col: dict | None = None) -> pd.Series:
    """Weighted mean of the factors. Where a factor is NaN (no data), its weight is
    shared among the others in proportion, so a gap is neither low nor high need."""
    factor_to_col = FACTOR_TO_COL if factor_to_col is None else factor_to_col
    values = pd.DataFrame({k: df[col] for k, col in factor_to_col.items()})
    weights = pd.Series({k: wn.get(k, 0.0) for k in factor_to_col})
    out = (values.fillna(0.0) * weights).sum(axis=1) / (values.notna() * weights).sum(axis=1)
    return out.clip(0, 1)


def add_priority_class(df: pd.DataFrame) -> pd.DataFrame:
    pz = df["priority_zone_score"]
    df["priority_class"] = np.select(
        [pz >= PRIORITY_HIGH_MIN, pz >= PRIORITY_MEDIUM_MIN],
        ["High", "Medium"],
        default="Low",
    )
    return df


# --------------------------------------------------------------------------------------
# Sensitivity analysis  (notebook cells 10, 12, 16, 17)
# --------------------------------------------------------------------------------------
HIGHLIGHT = {  # one fixed colour per community, the same in every chart
    "09O": "#2a78d6",
    "TWINHILLS": "#eb6834",
    "SADDLE RIDGE INDUSTRIAL": "#1baf7a",
    "13H": "#4a3aa7",
}
INK, MUTED, GREY = "#222222", "#5f5f5f", "#b4b4b4"


def ordinal(n: int) -> str:
    suffix = "th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return f"{n}{suffix}"


def spread_labels(ys: list[float], gap: float) -> np.ndarray:
    """Push label positions apart until each neighbouring pair is at least gap apart."""
    order = np.argsort(ys)
    pos = np.array(ys, float)[order]
    for _ in range(3000):
        moved = False
        for i in range(len(pos) - 1):
            short = gap - (pos[i + 1] - pos[i])
            if short > 1e-9:
                pos[i] -= short / 2
                pos[i + 1] += short / 2
                moved = True
        if not moved:
            break
    out = np.empty(len(pos))
    out[order] = pos
    return out


def sensitivity_plot(data: pd.DataFrame, top: list[str], factor: str, kind: str,
                     highlight: list[str], title: str, note: str, path: str) -> None:
    """One line per top-ten community, named at its right-hand end. kind: "rank" or "score"."""
    label = factor.replace("_", " ")
    is_rank = kind == "rank"
    fig, ax = plt.subplots(figsize=(11, 7.6))
    fig.subplots_adjust(left=0.08, right=0.695, top=0.845, bottom=0.205)

    for name in sorted(top, key=lambda n: n in highlight):
        hi = name in highlight
        ax.plot(WEIGHT_VARIATIONS, data.loc[name, WEIGHT_VARIATIONS], marker="o",
                color=HIGHLIGHT[name] if hi else GREY, lw=3 if hi else 1.8, ms=8 if hi else 5.5,
                mec="white", mew=1.2, zorder=3 if hi else 2, clip_on=False)

    values = data.loc[top, WEIGHT_VARIATIONS].to_numpy()
    if is_rank:
        last = int(values.max())
        ax.set_ylim(last + 0.6, 0.4)
        ax.set_yticks([1, *range(5, last + 1, 5)] if last > 18 else list(range(1, last + 1, 2)))
        ax.set_ylabel("Rank (1 = highest priority)", fontsize=13, color=MUTED)
    else:
        pad = (values.max() - values.min()) * 0.06
        ax.set_ylim(values.min() - pad, values.max() + pad)
        ax.set_ylabel("Priority score", fontsize=13, color=MUTED)

    y0, y1 = ax.get_ylim()
    ends = [data.loc[name, WEIGHT_VARIATIONS[-1]] for name in top]
    for name, end, pos in zip(top, ends, spread_labels(ends, abs(y1 - y0) * 0.047)):
        hi = name in highlight
        shown = name if any(c.isdigit() for c in name) else name.title()
        value = ordinal(int(end)) if is_rank else f"{end:.2f}"
        ax.plot([0.304, 0.312], [end, pos], color=HIGHLIGHT[name] if hi else GREY, lw=1, clip_on=False)
        ax.text(0.314, pos, f"{shown}  {value}", va="center", fontsize=13,
                color=INK if hi else MUTED, weight="bold" if hi else "normal", clip_on=False)

    used = WEIGHTS[factor]
    ax.set_xlim(0.045, 0.304)
    ax.set_xticks(WEIGHT_VARIATIONS)
    ax.set_xticklabels([f"{w:.0%}" for w in WEIGHT_VARIATIONS])
    ax.axvline(used, color="#8a8a8a", lw=1.2, ls=(0, (4, 3)), zorder=1)
    ax.annotate(f"Weight used: {used:.0%}", (used, 1), xycoords=("data", "axes fraction"),
                xytext=(0, 5), textcoords="offset points", ha="center", fontsize=12, color=MUTED)
    ax.set_xlabel(f"Weight given to {label}", fontsize=13, color=MUTED)
    ax.grid(axis="y", color="#e8e8e8", lw=1)
    ax.set_axisbelow(True)
    ax.tick_params(labelsize=13, colors=MUTED, length=0)
    for spine in ax.spines.values():
        spine.set_visible(False)

    measure = "Rank" if is_rank else "Priority score"
    fig.text(0.02, 0.955, title, fontsize=17.5, weight="bold", color=INK)
    fig.text(0.02, 0.915, f"{measure} of the study's top ten communities as the {label} weight changes",
             fontsize=13, color=MUTED)
    fig.text(0.02, 0.025, note, fontsize=12, color=MUTED, va="bottom", linespacing=1.45)
    fig.savefig(path, dpi=160, facecolor="white")
    plt.close(fig)
    print(f"  wrote {os.path.basename(path)}")


def run_sensitivity(df: pd.DataFrame, out_dir: str) -> None:
    top = df.sort_values("composite_score", ascending=False)["name"].head(10).tolist()

    def sweep(factor: str) -> tuple[pd.DataFrame, pd.DataFrame]:
        scores = pd.DataFrame(
            {w: weighted_composite(df, normalized_weights({**WEIGHTS, factor: w})).values
             for w in WEIGHT_VARIATIONS},
            index=df["name"],
        )
        return scores, scores.rank(ascending=False, method="min")

    health, health_rank = sweep("tree_health")
    equity, equity_rank = sweep("equity")
    first, last = WEIGHT_VARIATIONS[0], WEIGHT_VARIATIONS[-1]
    saddle = "SADDLE RIDGE INDUSTRIAL"

    # The titles state findings, so stop if the data no longer supports them.
    for ranks in (health_rank, equity_rank):
        if not ((ranks.loc["09O"] == 1).all() and (ranks.loc["TWINHILLS"] == 2).all()):
            raise SystemExit("Sensitivity titles say the top two hold, but they do not: rewrite them.")
    rated = df.set_index("name").loc[top, "tree_health_score"].dropna().index.tolist()
    if rated != [saddle]:
        raise SystemExit(f"Sensitivity notes name {saddle} as the only rated top-ten community; found {rated}.")
    if (equity.loc[top, last] - equity.loc[top, first]).idxmin() != "13H":
        raise SystemExit("Sensitivity titles say 13H loses the most score, but it does not: rewrite them.")
    s0, s1 = (ordinal(int(health_rank.loc[saddle, w])) for w in (first, last))
    h0, h1 = (ordinal(int(equity_rank.loc["13H", w])) for w in (first, last))

    rescaled = "When one weight changes, the others are rescaled so that all weights add up to 100%."
    axis = "The score axis does not start at zero."

    def out(fname: str) -> str:
        return os.path.join(out_dir, fname)

    sensitivity_plot(
        health, top, "tree_health", "score", [saddle],
        "In the top ten, only Saddle Ridge Industrial's score moves",
        f"The other nine have no tree-health score, so this weight does not affect them.\n{rescaled}\n{axis}",
        out("score_weighting_sensitivity.png"),
    )
    sensitivity_plot(
        health_rank, top, "tree_health", "rank", ["09O", "TWINHILLS", saddle],
        f"The top two hold; Saddle Ridge Industrial climbs from {s0} to {s1}",
        "Only Saddle Ridge Industrial has a tree-health score here. The other nine keep the same score,\n"
        f"but can change rank because other communities' scores move.\n{rescaled}",
        out("rank_sensitivity.png"),
    )
    sensitivity_plot(
        equity_rank, top, "equity", "rank", ["09O", "TWINHILLS", "13H"],
        f"The top two hold; 13H falls from {h0} to {h1} as equity counts for more",
        rescaled, out("equity_rank_sensitivity.png"),
    )
    sensitivity_plot(
        equity, top, "equity", "score", ["09O", "TWINHILLS", "13H"],
        "13H loses the most as equity counts for more",
        f"{rescaled}\n{axis}", out("equity_score_sensitivity.png"),
    )


# --------------------------------------------------------------------------------------
# Correlation heatmap  (notebook cell 27, pure-matplotlib version)
# --------------------------------------------------------------------------------------
def correlation_heatmap(df: pd.DataFrame, out_dir: str) -> None:
    cols = [c for c in ALL_SCORE_COLUMNS if c in df.columns]
    dropped = [c for c in ALL_SCORE_COLUMNS if c not in df.columns]
    if dropped:
        print(f"  ! WARNING: {dropped} not available -> heatmap is {len(cols)}x{len(cols)}, "
              f"not the full {len(ALL_SCORE_COLUMNS)}x{len(ALL_SCORE_COLUMNS)}")
    corr = df[cols].corr()
    const_cols = [c for c in cols if df[c].nunique(dropna=True) <= 1]
    if const_cols:
        print(f"  ! note: {const_cols} constant this run -> NaN correlation row/col")

    n = len(cols)
    fig, ax = plt.subplots(figsize=(1.2 * n + 2, 1.0 * n + 2))
    data = corr.to_numpy(dtype=float)
    im = ax.imshow(np.ma.masked_invalid(data), cmap="coolwarm", vmin=-1, vmax=1)
    ax.set_xticks(range(n))
    ax.set_yticks(range(n))
    ax.set_xticklabels(cols, rotation=45, ha="right")
    ax.set_yticklabels(cols)
    for i in range(n):
        for j in range(n):
            v = data[i, j]
            txt = "nan" if np.isnan(v) else f"{v:.2f}"
            ax.text(j, i, txt, ha="center", va="center", fontsize=8,
                    color="black" if (np.isnan(v) or abs(v) < 0.6) else "white")
    ax.set_title("Correlation Heatmap of All Calculated Factors")
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    fig.tight_layout()
    fig.savefig(os.path.join(out_dir, "all_scores_correlation_heatmap.png"))
    plt.close(fig)
    print("  wrote all_scores_correlation_heatmap.png")


# --------------------------------------------------------------------------------------
# Dashboards  (reconstructed from the committed HTML shells in media/datasets/)
# --------------------------------------------------------------------------------------
COLAB_HOOK_RE = re.compile(r"google\.colab\.kernel\.invokeFunction\([^;]*?\)\s*;")
DATA_ARRAY_RE = re.compile(r"(const\s+raw(?:Data)?\s*=\s*)\[.*?\]\s*;", re.S)
CORR_OBJ_RE = re.compile(r"(const\s+corrData\s*=\s*)\{.*?\}\s*;", re.S)


def _corr_obj(df: pd.DataFrame, cols: list[str]) -> dict:
    c = df[cols].corr()
    return {
        "columns": cols,
        "index": cols,
        "data": [[None if pd.isna(c.loc[r, k]) else round(float(c.loc[r, k]), 6) for k in cols] for r in cols],
    }


def rebuild_dashboard(src_path: str, out_path: str, records: list[dict], df: pd.DataFrame) -> None:
    if not os.path.exists(src_path):
        print(f"  ! skip {os.path.basename(out_path)} -- shell not found at {src_path}")
        return
    html = open(src_path, encoding="utf-8", errors="replace").read()
    html = COLAB_HOOK_RE.sub("void 0;", html)

    payload = json.dumps(records, separators=(",", ":"))
    html, n = DATA_ARRAY_RE.subn(lambda m: m.group(1) + payload + ";", html, count=1)
    if n != 1:
        print(f"  ! {os.path.basename(out_path)}: expected 1 data array, replaced {n} -- SKIPPED")
        return

    if "corrData" in html:
        obj = json.dumps(_corr_obj(df, PRIORITY_CORR_COLS), separators=(",", ":"))
        html, _ = CORR_OBJ_RE.subn(lambda m: m.group(1) + obj + ";", html, count=1)

    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"  wrote {os.path.basename(out_path)} ({len(records)} communities)")


def json_records(df: pd.DataFrame) -> list[dict]:
    """Rows as dicts with None for missing values (NaN is not valid JSON)."""
    return df.astype(object).where(df.notna(), None).to_dict("records")


def build_dashboards(df: pd.DataFrame, dash_src: str, out_dir: str) -> None:
    full = df.sort_values("composite_score", ascending=False)

    base = json_records(full[DASHBOARD_BASE_COLS])
    with_class = json_records(full[DASHBOARD_BASE_COLS + ["priority_class"]])
    priority_subset = (
        json_records(full[full["composite_score"] >= PRIORITY_DASHBOARD_MIN_COMPOSITE][DASHBOARD_BASE_COLS])
    )

    jobs = [
        ("calgary_planting_priority_dashboard.html", priority_subset),
        ("calgary_tree_dashboard.html", with_class),
        ("calgary_tree_suitability_dashboard.html", with_class),
        ("Stakeholder_Executive_Summary.html", base),
    ]
    for fname, records in jobs:
        rebuild_dashboard(os.path.join(dash_src, fname), os.path.join(out_dir, fname), records, df)


# --------------------------------------------------------------------------------------
def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--csv-dir", default=DEFAULT_CSV_DIR, help="folder holding the *_score.csv files")
    ap.add_argument("--dashboard-src", default=DEFAULT_DASH_SRC, help="folder holding the committed dashboard HTML shells")
    ap.add_argument("--out-dir", default=HERE, help="where to write rebuilt artifacts")
    args = ap.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)
    print(f"CSV dir       : {args.csv_dir}")
    print(f"Dashboard src : {args.dashboard_src}")
    print(f"Out dir       : {args.out_dir}\n")

    print("Loading score CSVs...")
    df = load_scores(args.csv_dir)
    print(f"  merged: {len(df)} communities, columns: {list(df.columns)}\n")

    print("Sanity check...")
    verify_legacy_composite(df)
    df = rebuild_equity(df, args.csv_dir)
    df = rebuild_land_scores(df, args.csv_dir)
    df = rebuild_tree_health(df, args.csv_dir)
    df = compute_official_composite(df)
    df = add_priority_class(df)
    print(f"  priority_class counts: {df['priority_class'].value_counts().to_dict()}\n")

    print("Sensitivity analysis...")
    run_sensitivity(df, args.out_dir)
    print()

    print("Correlation heatmap...")
    correlation_heatmap(df, args.out_dir)
    print()

    print("Dashboards...")
    build_dashboards(df, args.dashboard_src, args.out_dir)
    print()

    combined = os.path.join(args.out_dir, "scores_combined.csv")
    df.to_csv(combined, index=False)
    dash_json = os.path.join(args.out_dir, "scores_for_dashboard.json")
    with open(dash_json, "w", encoding="utf-8") as f:
        json.dump(
            json_records(df.sort_values("composite_score", ascending=False)[DASHBOARD_BASE_COLS + ["priority_class"]]),
            f,
            indent=2,
        )
    print(f"wrote {os.path.basename(combined)} and {os.path.basename(dash_json)}")
    print("\nDone.")


if __name__ == "__main__":
    main()
