"""Check the equity scores against the City's Calgary Equity Index, before and after the fix.

    python check_equity.py            # use the committed copy of the index
    python check_equity.py --refresh  # download the City's current values first

Prints both correlations and writes before-and-after-check.png. Run build_repro.py first if
scores_combined.csv is missing. Needs pandas and matplotlib.

The City's index is higher where people are better off; equity_score is higher where need is
greater, so a strong negative correlation is expected. The scores derive from this index, so
this checks that they reached the right communities, not that the index itself is right.
inputs/calgary_equity_index.csv was made on 2026-12-28 from https://data.calgary.ca/d/xeek-u7v8.
"""
import csv
import json
import sys
import urllib.parse
import urllib.request
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

HERE = Path(__file__).resolve().parent
INDEX = HERE / "inputs" / "calgary_equity_index.csv"
URL = "https://data.calgary.ca/resource/xeek-u7v8.json"
SURFACE, INK, MUTED = "#fcfcfb", "#0b0b0b", "#52514e"
PANELS = (("equity_score_notebook_misaligned", "Before: almost no relationship"),
          ("equity_score", "After: the expected pattern"))


def refresh():
    query = {"$select": "csa,communities,value", "$where": "indicator='TOTAL WEIGHTED SCORE'",
             "$order": "csa", "$limit": 1000}
    with urllib.request.urlopen(f"{URL}?{urllib.parse.urlencode(query)}", timeout=60) as r:
        rows = json.load(r)
    with open(INDEX, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["csa", "communities", "value"])
        w.writerows([r["csa"], r.get("communities", ""), r.get("value", "")] for r in rows)


def load():
    """Scores next to the City's index, for communities that match by name.

    The City scores areas that can hold several communities; each gets its area's score."""
    index = pd.read_csv(INDEX, dtype={"csa": str}).dropna(subset=["communities", "value"])
    index = index.assign(name=index["communities"].str.split(",")).explode("name")
    index["name"] = index["name"].str.strip().str.upper()
    city = index.groupby("name", as_index=False)["value"].mean()
    scores = pd.read_csv(HERE / "scores_combined.csv")[["name"] + [column for column, _ in PANELS]]
    return scores.merge(city, on="name", validate="1:1").dropna()


def draw(df):
    plt.rcParams["font.family"] = ["Segoe UI", "DejaVu Sans"]
    fig, axes = plt.subplots(1, 2, figsize=(12, 6.75), dpi=125, facecolor=SURFACE, sharey=True)
    for ax, (column, title) in zip(axes, PANELS):
        ax.set_facecolor(SURFACE)
        ax.scatter(df["value"], df[column], s=64, color="#2a78d6", edgecolor=SURFACE, linewidth=1.2)
        ax.set_title(title, loc="left", fontsize=18, weight="bold", color=INK, pad=30)
        ax.text(0, 1.03, f"Correlation {df['value'].corr(df[column]):.2f}".replace("-", "\u2212"),
                transform=ax.transAxes, fontsize=14, color=MUTED)
        ax.grid(color="#e1e0d9", linewidth=0.8)
        ax.set_axisbelow(True)
        ax.tick_params(length=0, labelsize=12, labelcolor=MUTED)
        ax.spines[["top", "right"]].set_visible(False)
        ax.spines[["left", "bottom"]].set_color("#c3c2b7")
        ax.set_xlabel("City's equity index (higher = better off)", fontsize=13, color=MUTED)
    axes[0].set_ylabel("My need score (higher = more need)", fontsize=13, color=MUTED)
    fig.subplots_adjust(left=0.075, right=0.975, top=0.73, bottom=0.2, wspace=0.08)
    fig.text(0.03, 0.92, "One comparison exposed the error", fontsize=25, weight="bold", color=INK)
    fig.text(0.03, 0.03, f"Each dot is one of {len(df)} Calgary communities that could be matched by name.\n"
             "Data: City of Calgary open data. Analysis: Dramane Salifou, Synaptiq Atelier. "
             "Not a City of Calgary publication.", fontsize=12, color=MUTED, linespacing=1.4)
    fig.savefig(HERE / "before-and-after-check.png", facecolor=SURFACE)


def main():
    if "--refresh" in sys.argv[1:]:
        refresh()
    df = load()
    print(f"{len(df)} communities matched by name")
    for column, _ in PANELS:
        print(f"  {column}: correlation {df['value'].corr(df[column]):.3f}")
    draw(df)


if __name__ == "__main__":
    main()
