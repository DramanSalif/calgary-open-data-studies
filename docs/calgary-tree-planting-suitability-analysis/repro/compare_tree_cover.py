"""Compare tree cover with social need in Calgary's established residential communities.

    python compare_tree_cover.py

Prints the figures and writes tree-cover-by-need.png. Run build_repro.py first if
scores_combined.csv is missing. Needs pandas and matplotlib.

Communities are split into four equal-sized groups by equity_score (higher = greater need).
Each group's tree cover is its total canopy area divided by its total land area. New,
industrial and undeveloped areas are left out: they have few trees because of what they are,
which makes the gap look larger. This describes a pattern; it does not explain its cause.
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

HERE = Path(__file__).resolve().parent
GROUPS = ["Lowest need", "Lower-middle", "Upper-middle", "Highest need"]
SURFACE, INK, MUTED = "#fcfcfb", "#0b0b0b", "#52514e"


def load():
    scores = pd.read_csv(HERE / "scores_combined.csv")[["name", "equity_score"]]
    land = pd.read_csv(HERE / "inputs" / "land_measures.csv")
    features = json.loads((HERE / "inputs" / "community_districts.geojson").read_text(encoding="utf-8"))["features"]
    districts = pd.DataFrame([f["properties"] for f in features])
    df = scores.merge(districts, on="name", validate="1:1").merge(land, on="name", validate="1:1")
    return df[df["equity_score"].notna()]


def cover_by_need(df):
    """Percent of land under trees in each need group."""
    groups = df.groupby(pd.qcut(df["equity_score"], 4, labels=GROUPS), observed=True)
    return 100 * groups["canopy_m2"].sum() / groups["area_m2"].sum()


def draw(cover, count):
    plt.rcParams["font.family"] = ["Segoe UI", "DejaVu Sans"]
    fig, ax = plt.subplots(figsize=(12, 6.75), dpi=125, facecolor=SURFACE)
    ax.set_facecolor(SURFACE)
    for i, value in enumerate(cover):
        ax.barh(3 - i, value, height=0.56, color="#2a78d6")
        ax.text(value + 0.25, 3 - i, f"{value:.1f}%", va="center", fontsize=20, color=INK, weight="semibold")
    ax.set_yticks([3, 2, 1, 0], GROUPS, fontsize=17, color=INK)
    ax.set_xlim(0, 18.5)
    ax.set_xticks([])
    ax.tick_params(length=0)
    ax.spines[["top", "right", "bottom"]].set_visible(False)
    ax.spines["left"].set_color("#c3c2b7")
    fig.subplots_adjust(left=0.165, right=0.97, top=0.77, bottom=0.17)
    fig.text(0.03, 0.92, "Calgary's higher-need neighbourhoods have less tree cover", fontsize=25, weight="bold", color=INK)
    fig.text(0.03, 0.85, f"Share of land under tree canopy, {count} established residential communities in four groups by social need",
             fontsize=15, color=MUTED)
    fig.text(0.03, 0.045, "Data: City of Calgary open data (2022 tree canopy; community averages from the Calgary Equity Index).\n"
             "Analysis: Dramane Salifou, Synaptiq Atelier. Not a City of Calgary publication.",
             fontsize=12, color=MUTED, linespacing=1.4)
    fig.savefig(HERE / "tree-cover-by-need.png", facecolor=SURFACE)


def main():
    df = load()
    established = df[(df["class"] == "Residential") & (df["srg"] == "ESTABLISHED")]
    for label, part in (("All communities with equity data", df), ("Established residential communities", established)):
        print(f"{label} ({len(part)}):", ", ".join(f"{k} {v:.1f}%" for k, v in cover_by_need(part).items()))
    draw(cover_by_need(established), len(established))


if __name__ == "__main__":
    main()
