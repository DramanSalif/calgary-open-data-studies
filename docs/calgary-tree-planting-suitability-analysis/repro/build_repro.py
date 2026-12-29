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
    factor_to_col = FACTOR_TO_COL if factor_to_col is None else factor_to_col
    out = sum(df[factor_to_col[k]] * wn.get(k, 0.0) for k in factor_to_col)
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
def run_sensitivity(df: pd.DataFrame, out_dir: str) -> None:
    df = df.copy()
    df["composite_score_baseline"] = df["composite_score"]
    baseline_top_10 = (
        df.sort_values("composite_score_baseline", ascending=False)["name"].head(10).tolist()
    )

    def sweep(factor: str, col_tpl: str) -> None:
        for wv in WEIGHT_VARIATIONS:
            cw = dict(WEIGHTS)
            cw[factor] = wv
            wn = normalized_weights(cw)
            df[col_tpl.format(wv)] = weighted_composite(df, wn)

    def score_plot(factor: str, col_tpl: str, title: str, fname: str) -> None:
        plt.figure(figsize=(12, 7))
        for name in baseline_top_10:
            ys = [df.loc[df["name"] == name, col_tpl.format(wv)].values[0] for wv in WEIGHT_VARIATIONS]
            plt.plot(WEIGHT_VARIATIONS, ys, marker="s", label=name)
        plt.title(title)
        plt.xlabel(f"{factor} Weight")
        plt.ylabel("Composite Score")
        plt.legend(bbox_to_anchor=(1.05, 1), loc="upper left")
        plt.grid(True, linestyle="--", alpha=0.6)
        plt.tight_layout()
        plt.savefig(os.path.join(out_dir, fname))
        plt.close()
        print(f"  wrote {fname}")

    def rank_plot(col_tpl: str, rank_tpl: str, title: str, xlabel: str, fname: str) -> None:
        for wv in WEIGHT_VARIATIONS:
            df[rank_tpl.format(wv)] = df[col_tpl.format(wv)].rank(ascending=False, method="min")
        rows = [
            {"Community": name, "Weight": wv, "Rank": df.loc[df["name"] == name, rank_tpl.format(wv)].values[0]}
            for wv in WEIGHT_VARIATIONS
            for name in baseline_top_10
        ]
        rdf = pd.DataFrame(rows)
        plt.figure(figsize=(12, 7))
        for name in baseline_top_10:
            sub = rdf[rdf["Community"] == name]
            plt.plot(sub["Weight"], sub["Rank"], marker="o", label=name)
        plt.gca().invert_yaxis()
        plt.title(title)
        plt.xlabel(xlabel)
        plt.ylabel("Community Rank (1 = Highest Priority)")
        plt.legend(bbox_to_anchor=(1.05, 1), loc="upper left")
        plt.grid(True, linestyle="--", alpha=0.6)
        plt.tight_layout()
        plt.savefig(os.path.join(out_dir, fname))
        plt.close()
        print(f"  wrote {fname}")

    # --- tree_health sweep (cells 10 + 12) ---
    sweep("tree_health", "composite_score_sa_{:.2f}")
    score_plot(
        "tree_health",
        "composite_score_sa_{:.2f}",
        "Score Sensitivity of Baseline Top 10 Communities to tree_health Weight",
        "score_weighting_sensitivity.png",
    )
    rank_plot(
        "composite_score_sa_{:.2f}",
        "rank_sa_{:.2f}",
        "Rank Sensitivity of Baseline Top 10 Communities to Tree Health Weight",
        "Tree Health Weight",
        "rank_sensitivity.png",
    )

    # --- equity sweep (cells 16 + 17) ---
    sweep("equity", "composite_score_eq_sa_{:.2f}")
    rank_plot(
        "composite_score_eq_sa_{:.2f}",
        "rank_eq_sa_{:.2f}",
        "Rank Sensitivity of Top 10 Communities to Equity Weight",
        "Equity Weight",
        "equity_rank_sensitivity.png",
    )
    score_plot(
        "equity",
        "composite_score_eq_sa_{:.2f}",
        "Score Sensitivity of Top 10 Communities to Equity Weight",
        "equity_score_sensitivity.png",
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


def build_dashboards(df: pd.DataFrame, dash_src: str, out_dir: str) -> None:
    full = df.sort_values("composite_score", ascending=False)

    base = full[DASHBOARD_BASE_COLS].to_dict("records")
    with_class = full[DASHBOARD_BASE_COLS + ["priority_class"]].to_dict("records")
    priority_subset = (
        full[full["composite_score"] >= PRIORITY_DASHBOARD_MIN_COMPOSITE][DASHBOARD_BASE_COLS].to_dict("records")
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
            df.sort_values("composite_score", ascending=False)[DASHBOARD_BASE_COLS + ["priority_class"]].to_dict("records"),
            f,
            indent=2,
        )
    print(f"wrote {os.path.basename(combined)} and {os.path.basename(dash_json)}")
    print("\nDone.")


if __name__ == "__main__":
    main()
