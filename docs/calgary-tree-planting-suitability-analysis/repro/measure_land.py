"""Measure tree canopy and pervious ground in each community district.

    python measure_land.py CANOPY.geojson LAND_COVER.geojson [LAND_COVER_2.geojson ...]

Writes inputs/land_measures.csv, which build_repro.py turns into canopy_cover_score and
land_cover_suitability_score. Needs numpy, shapely and pyproj. Only for re-measuring: the
result is committed, because the layers are too large to commit.

Layers (City of Calgary Open Data):
- Tree Canopy 2022, https://data.calgary.ca/d/mn2n-4z98, as GeoJSON with one feature per line
- Citywide Land Cover, https://data.calgary.ca/d/as2i-6z3n; only shapes whose ldscmetric is
  Permeable or NatCover are used. It can be split over several files.

Also records the mean patch size, the figure the notebook used by mistake instead of the
covered area, so the wrong scores can be traced.
"""
import csv
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import shapely
from pyproj import Transformer

HERE = Path(__file__).resolve().parent
PERVIOUS = {"permeable", "natcover"}
BATCH = 500
PARTS = 24


def to_utm(shapes):
    t = Transformer.from_crs(4326, 32611, always_xy=True)
    return shapely.make_valid(shapely.transform(shapes, lambda c: np.column_stack(t.transform(c[:, 0], c[:, 1]))))


def districts():
    features = json.loads((HERE / "inputs" / "community_districts.geojson").read_text(encoding="utf-8"))["features"]
    names = [f["properties"]["name"] for f in features]
    return names, to_utm(shapely.from_geojson([json.dumps(f["geometry"]) for f in features]))


def add_overlap(geojson, polygons, tree, totals):
    """Row 0: covered area. Row 1: covered area x whole patch area."""
    shapes = to_utm(shapely.from_geojson(geojson))
    i, j = tree.query(shapes, predicate="intersects")
    area = shapely.area(shapely.intersection(shapes[i], polygons[j]))
    np.add.at(totals[0], j, area)
    np.add.at(totals[1], j, area * shapely.area(shapes)[i])


def canopy_part(job):
    path, start, end = job
    _, polygons = districts()
    tree, totals, batch = shapely.STRtree(polygons), np.zeros((2, len(polygons))), []
    with open(path, "rb") as f:
        if start:
            f.seek(start - 1)
            f.readline()
        while f.tell() < end:
            line = f.readline()
            if not line.startswith(b'{"type":"Feature"'):
                continue
            geometry = json.loads(line.strip().rstrip(b","))["geometry"]
            if geometry:
                batch.append(json.dumps(geometry))
            if len(batch) == BATCH:
                add_overlap(batch, polygons, tree, totals)
                batch = []
    if batch:
        add_overlap(batch, polygons, tree, totals)
    return totals


def pervious_file(path):
    _, polygons = districts()
    totals = np.zeros((2, len(polygons)))
    features = json.loads(Path(path).read_text(encoding="utf-8"))["features"]
    keep = [json.dumps(f["geometry"]) for f in features
            if f["geometry"] and str(f["properties"]["ldscmetric"]).strip().lower() in PERVIOUS]
    if keep:
        add_overlap(keep, polygons, shapely.STRtree(polygons), totals)
    return totals


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    canopy, *land_cover = sys.argv[1:]
    size = os.path.getsize(canopy)
    edges = [size * i // PARTS for i in range(PARTS + 1)]
    with ProcessPoolExecutor(5) as pool:
        trees = sum(pool.map(canopy_part, [(canopy, a, b) for a, b in zip(edges, edges[1:])]))
        ground = sum(pool.map(pervious_file, land_cover))
    names, polygons = districts()
    out = HERE / "inputs" / "land_measures.csv"
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["name", "area_m2", "canopy_m2", "pervious_m2", "canopy_mean_patch_m2", "pervious_mean_patch_m2"])
        for i, name in enumerate(names):
            patches = [t[1][i] / t[0][i] if t[0][i] else 0.0 for t in (trees, ground)]
            w.writerow([name] + [round(v, 1) for v in (polygons[i].area, trees[0][i], ground[0][i], *patches)])
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
