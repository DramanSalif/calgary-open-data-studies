"""Draw the tree study's score maps and figure thumbnails from scores_combined.csv.

    python build_maps.py [--out-dir DIR]     # run build_repro.py first

Reads inputs/community_districts.geojson: the City of Calgary's community district
boundaries (name, class, sector, growth stage), taken from the map the notebook exported
and rounded to about a metre. Needs pandas, numpy and matplotlib.
"""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.collections import PatchCollection
from matplotlib.path import Path as MplPath
from matplotlib.patches import PathPatch

HERE = Path(__file__).resolve().parent
RAMP = ["#ffffcc", "#c7e9b4", "#7fcdbb", "#41b6c4", "#2c7fb8", "#253494"]
NO_DATA = "#bdbdbd"

MAP_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Calgary tree-planting suitability by community district</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/leaflet@1.9.3/dist/leaflet.css">
<script src="https://cdn.jsdelivr.net/npm/leaflet@1.9.3/dist/leaflet.js"></script>
<style>
html, body, #map { height: 100%; margin: 0; }
.legend { background: #fff; padding: 8px 10px; font: 13px/1.5 sans-serif; border-radius: 4px; box-shadow: 0 1px 4px rgba(0,0,0,.3); }
.legend i { display: inline-block; width: 14px; height: 14px; margin-right: 6px; vertical-align: -2px; border: 1px solid #999; }
</style>
</head>
<body>
<div id="map"></div>
<script>
const districts = __GEOJSON__;
const edges = __EDGES__, ramp = __RAMP__;
const color = v => { let i = 0; while (i < ramp.length - 1 && v >= edges[i + 1]) i++; return ramp[i]; };
const map = L.map('map').setView([51.0447, -114.0719], 10);
L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}',
  { maxZoom: 19, attribution: 'Tiles &copy; Esri | Boundaries: City of Calgary Open Data' }).addTo(map);
const layer = L.geoJSON(districts, {
  style: f => ({ color: '#000', weight: 1, opacity: 0.2, fillColor: color(f.properties.score), fillOpacity: 0.7 }),
  onEachFeature: (f, l) => {
    const p = f.properties;
    l.bindTooltip(`<strong>${p.name}</strong><br>Score: ${p.score.toFixed(3)}<br>Rank: ${p.rank} of ${districts.features.length}` +
      `<br>Equity: ${p.equity === null ? 'no data' : p.equity.toFixed(3)}`, { sticky: true });
  }
}).addTo(map);
map.fitBounds(layer.getBounds());
const legend = L.control({ position: 'topright' });
legend.onAdd = () => {
  const div = L.DomUtil.create('div', 'legend');
  div.innerHTML = '<strong>Planting suitability</strong><br>' + ramp.map((c, i) =>
    `<i style="background:${c}"></i>${edges[i].toFixed(2)} to ${edges[i + 1].toFixed(2)}`).join('<br>');
  return div;
};
legend.addTo(map);
</script>
</body>
</html>
"""


def load():
    df = pd.read_csv(HERE / "scores_combined.csv").set_index("name")
    df["rank"] = df["composite_score"].rank(ascending=False, method="min").astype(int)
    geo = json.loads((HERE / "inputs" / "community_districts.geojson").read_text(encoding="utf-8"))
    names = [f["properties"]["name"] for f in geo["features"]]
    if sorted(names) != sorted(df.index):
        raise SystemExit("ERROR: the districts and the scores do not cover the same communities")
    return df, geo


def equal_steps(values):
    return np.linspace(values.min(), values.max(), len(RAMP) + 1)


def web_map(df, geo, path):
    features = []
    for f in geo["features"]:
        row = df.loc[f["properties"]["name"]]
        equity = None if pd.isna(row["equity_score"]) else round(float(row["equity_score"]), 4)
        features.append({"type": "Feature", "geometry": f["geometry"], "properties": {
            "name": row.name, "score": round(float(row["composite_score"]), 4),
            "rank": int(row["rank"]), "equity": equity}})
    data = json.dumps({"type": "FeatureCollection", "features": features}, separators=(",", ":"))
    html = (MAP_HTML.replace("__EDGES__", json.dumps([round(float(e), 4) for e in equal_steps(df["composite_score"])]))
            .replace("__RAMP__", json.dumps(RAMP)).replace("__GEOJSON__", data))
    path.write_text(html, encoding="utf-8", newline="\n")


def outline(geometry):
    polygons = geometry["coordinates"] if geometry["type"] == "MultiPolygon" else [geometry["coordinates"]]
    rings = [np.asarray(ring) for polygon in polygons for ring in polygon]
    codes = [[MplPath.MOVETO] + [MplPath.LINETO] * (len(r) - 2) + [MplPath.CLOSEPOLY] for r in rings]
    return MplPath(np.concatenate(rings), np.concatenate(codes))


def choropleth(df, geo, column, title, note):
    edges = equal_steps(df[column])
    fig, ax = plt.subplots(figsize=(10, 10))
    colors = []
    for f in geo["features"]:
        v = df.at[f["properties"]["name"], column]
        colors.append(NO_DATA if pd.isna(v) else RAMP[min(np.searchsorted(edges, v, "right") - 1, len(RAMP) - 1)])
    ax.add_collection(PatchCollection([PathPatch(outline(f["geometry"])) for f in geo["features"]],
                                      facecolors=colors, edgecolors="#555555", linewidths=0.4))
    ax.autoscale_view()
    ax.set_aspect(1 / np.cos(np.radians(51.04)))
    ax.axis("off")
    ax.set_title(title, fontsize=17, pad=12)
    handles = [plt.Rectangle((0, 0), 1, 1, fc=c, ec="#555555") for c in RAMP]
    labels = [f"{a:.2f} to {b:.2f}" for a, b in zip(edges, edges[1:])]
    if df[column].isna().any():
        handles.append(plt.Rectangle((0, 0), 1, 1, fc=NO_DATA, ec="#555555"))
        labels.append("No data")
    ax.legend(handles, labels, loc="lower left", fontsize=11, frameon=False)
    fig.text(0.5, 0.03, note, ha="center", fontsize=10, color="#444444")
    return fig


def bars(ax, data, title, color, xlim):
    ax.barh(data.index[::-1], data.values[::-1], color=color)
    for y, v in enumerate(data.values[::-1]):
        ax.annotate(f"{v:.3f}" if v < 1 else f"{v:.0f}", (v, y), xytext=(4, 0), textcoords="offset points", va="center")
    ax.set(title=title, xlim=xlim)
    ax.spines[["top", "right"]].set_visible(False)


def thumbnails(df, out):
    ranked = df["composite_score"].sort_values(ascending=False)
    critical = ranked[ranked > 0.70]
    fig, ax = plt.subplots(figsize=(12, 8), layout="constrained")
    bars(ax, critical.head(25), f"First 25 of the {len(critical)} communities above 0.70", "#b2432f", (0, 1))
    ax.axvline(0.70, color="#333333", linestyle="--", linewidth=1)
    fig.savefig(out / "critical_need_communities.png", dpi=100)
    plt.close(fig)

    fig, (left, right) = plt.subplots(1, 2, figsize=(18, 7), layout="constrained")
    left.hist(ranked, bins=np.linspace(0, 1, 41), color="#1f7a7a", edgecolor="white")
    left.set(title=f"Composite scores, all {len(ranked)} communities", xlabel="Composite score", ylabel="Communities", xlim=(0, 1))
    left.spines[["top", "right"]].set_visible(False)
    bars(right, ranked.head(10), "Top 10 communities", "#1f7a7a", (0, 1))
    fig.savefig(out / "full_ranked_suitability_summary.png", dpi=100)
    plt.close(fig)

    counts = df["priority_class"].value_counts().reindex(["High", "Medium", "Low"])
    fig, ax = plt.subplots(figsize=(12, 7), layout="constrained")
    bars(ax, counts, "Communities by planting priority class", ["#66bb6a", "#fbc02d", "#e53935"], (0, 250))
    fig.savefig(out / "priority_class_breakdown_dashboard.png", dpi=100)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out-dir", type=Path, default=HERE)
    out = parser.parse_args().out_dir
    df, geo = load()
    web_map(df, geo, out / "composite_score_map.html")
    note = "Boundaries and source data: City of Calgary Open Data. Independent analysis by Synaptiq Atelier."
    fig = choropleth(df, geo, "equity_score", "Equity score (higher = greater need)", note)
    fig.savefig(out / "equity_score_choropleth_1.png", dpi=100)
    plt.close(fig)
    thumbnails(df, out)
    print(f"Maps and thumbnails written to {out}")


if __name__ == "__main__":
    main()
