"""Draw the score histograms used in the "Final Report" blog post.

    python post_charts.py [--out-dir DIR]     # reads scores_combined.csv (see build_repro.py)
"""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
CHARTS = [
    ("priority_zone_score", "priority_zone_score_histogram.png", "Priority zone score", "#7b4f9d"),
    ("equity_score", "equity_score_histogram_fixed.png", "Equity score (higher = greater need)", "#3f8f5b"),
    ("composite_score", "composite_score_histogram.png", "Composite planting-suitability score", "#1f7a7a"),
]

parser = argparse.ArgumentParser()
parser.add_argument("--out-dir", type=Path, default=HERE)
out_dir = parser.parse_args().out_dir
df = pd.read_csv(HERE / "scores_combined.csv")
for column, filename, label, color in CHARTS:
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.hist(df[column], bins=np.linspace(0, 1, 41), color=color, edgecolor="white")
    mean = df[column].mean()
    ax.axvline(mean, color="#333333", linestyle="--", linewidth=1.2)
    ax.annotate(f"mean {mean:.3f}", (mean, 1), xycoords=("data", "axes fraction"),
                xytext=(-6, -14), textcoords="offset points", ha="right")
    ax.set(xlim=(0, 1), xlabel=label, ylabel="Community districts",
           title=f"{label.split(' (')[0]} across {df[column].count()} Calgary community districts")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=0.3)
    ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(out_dir / filename, dpi=100)
    plt.close(fig)
