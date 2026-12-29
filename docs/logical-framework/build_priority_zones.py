"""Build Calgary's planting priority zones from four City of Calgary open datasets.

This is the clean version of the zone build in ``cy-planting-priority-zones.ipynb``
(the run in its cell 52, with the loading and cleaning steps of cell 20). It writes
``calgary_priority_zones_final.geojson``, the layer behind the tree study's
``priority_zone_score``.

Every piece of land in the four datasets is classed as high, medium or low priority:

- high: planting beds the City does not maintain, plus parking pads, paved areas and
  parking lots, and gravel roads and areas;
- low: forest and the planting beds the City maintains;
- medium: grassland and shrubland.

Where layers overlap, high wins over low and low over medium. See README.md for the
reasoning behind each rule and where to download the data.

Usage::

    python build_priority_zones.py --data-dir data/ --out calgary_priority_zones_final.geojson
    python build_priority_zones.py --zones calgary_priority_zones_final.geojson --web-out zones.web.geojson

The second form skips the build and only writes the lighter copy the site's map loads.

Needs geopandas (1.0 or later).
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

import geopandas as gpd
import pandas as pd
import shapely
from shapely.validation import make_valid

SOURCE_CRS = "EPSG:4326"   # what the portal's GeoJSON exports use
WORK_CRS = "EPSG:26912"    # NAD83 / UTM zone 12N: metres, so areas are meaningful
MIN_AREA_M2 = 1.0          # pieces smaller than this are slivers, not land

# key -> (file name in --data-dir, portal dataset id, portal title)
DATASETS = {
    "maintained": ("Planting_Beds_(Maintained_as_per_LMA)_20250907.geojson", "i89d-xgp7",
                   "Planting Beds (Maintained as per LMA)"),
    "not_maintained": ("Planting_Beds_(Not_Maintained)_20250907.geojson", "jccd-g9r2",
                       "Planting Beds (Not Maintained)"),
    "land_cover": ("Citywide_Land_Cover_20250907.geojson", "as2i-6z3n", "Citywide Land Cover"),
    "impervious": ("Impervious_Surface_2021_20250906.geojson", "rgsu-3v7u", "Impervious Surface 2021"),
}

SURFACE_FIELD = "surface_type"
HARD_SURFACES = ("Parking Pad", "Paved Areas Or Paved Parking Lots", "Roads Gravel Or Gravel Areas")
LAND_COVER_FIELD = "lc_cat"
FOREST = ("Forest",)
GRASS = ("Grassland", "Shrubland")

HIGH, MEDIUM, LOW = "high priority", "medium priority", "low priority"

WEB_TOLERANCE_M = 2.0      # simplification for the site's map: keeps every class's area within 1%
WEB_GRID_DEG = 1e-5        # coordinates rounded to about a metre


def clean(gdf: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """Reproject to metres, repair geometry and drop empty or sliver features."""
    if gdf.crs is None:
        gdf = gdf.set_crs(SOURCE_CRS)
    gdf = gdf.to_crs(WORK_CRS)
    gdf = gdf[gdf.geometry.notna()].copy()
    gdf["geometry"] = gdf.geometry.apply(make_valid)
    return gdf[~gdf.is_empty & (gdf.geometry.area > MIN_AREA_M2)]


def select(gdf: gpd.GeoDataFrame, field: str, values: tuple[str, ...], dataset: str) -> gpd.GeoDataFrame:
    if field not in gdf.columns:
        raise SystemExit(f"{dataset}: expected a '{field}' column, found {sorted(gdf.columns)}")
    return gdf[gdf[field].isin(values)]


def tag(gdf: gpd.GeoDataFrame, priority: str) -> gpd.GeoDataFrame:
    return gpd.GeoDataFrame({"priority": [priority] * len(gdf)}, geometry=list(gdf.geometry), crs=WORK_CRS)


def erase(gdf: gpd.GeoDataFrame, *masks: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """Remove every part of ``gdf`` covered by any of ``masks``.

    The masks are unioned and split back into single polygons, so the overlay can use its
    spatial index; the notebook erased with one giant polygon, which gives the same shapes
    but took close to two hours.
    """
    mask = pd.concat(masks, ignore_index=True).union_all()
    mask = gpd.GeoDataFrame(geometry=[mask], crs=WORK_CRS).explode(ignore_index=True)
    mask = mask[mask.geom_type == "Polygon"]   # make_valid can leave stray lines or points
    out = gpd.overlay(gdf, mask, how="difference")
    out = out[out.geometry.notna()]
    return out[~out.is_empty & (out.geometry.area > MIN_AREA_M2)]


def build(layers: dict[str, gpd.GeoDataFrame]) -> gpd.GeoDataFrame:
    """Class the land in the four cleaned layers into high, low and medium priority."""
    high = pd.concat([
        tag(layers["not_maintained"], HIGH),
        tag(select(layers["impervious"], SURFACE_FIELD, HARD_SURFACES, "impervious"), HIGH),
    ], ignore_index=True)
    low_all = pd.concat([
        tag(select(layers["land_cover"], LAND_COVER_FIELD, FOREST, "land_cover"), LOW),
        tag(layers["maintained"], LOW),
    ], ignore_index=True)
    grass = tag(select(layers["land_cover"], LAND_COVER_FIELD, GRASS, "land_cover"), MEDIUM)

    low = erase(low_all, high)                 # high wins over low
    medium = erase(grass, high, low_all)       # and both win over medium

    zones = gpd.GeoDataFrame(pd.concat([high, low, medium], ignore_index=True), crs=WORK_CRS)
    invalid = ~zones.is_valid
    zones.loc[invalid, "geometry"] = zones.loc[invalid, "geometry"].apply(make_valid)
    return zones[~zones.is_empty & (zones.geometry.area > MIN_AREA_M2)].reset_index(drop=True)


def area_table(zones: gpd.GeoDataFrame) -> pd.DataFrame:
    """Area of each class, dissolved first so overlapping high-priority pieces count once."""
    areas = zones.dissolve(by="priority").geometry.area / 1e6
    table = pd.DataFrame({"area_km2": areas.round(1), "share_pct": (100 * areas / areas.sum()).round(1)})
    return table.reindex([HIGH, MEDIUM, LOW]).dropna()


def web_copy(zones: gpd.GeoDataFrame, tolerance: float = WEB_TOLERANCE_M) -> gpd.GeoDataFrame:
    """A lighter copy for the web map: one piece per polygon, simplified, in longitude/latitude.

    Each class is merged first, so shared edges between neighbouring pieces disappear. Then
    every polygon is simplified on its own in metres with ``preserve_topology``, which keeps
    its holes inside it. Simplifying the merged shapes without that once filled whole
    neighbourhoods: a gravel road around open land became a solid block of high priority.
    """
    merged = zones[["priority", "geometry"]].dissolve(by="priority", as_index=False)
    merged = merged.explode(ignore_index=True)
    merged = merged[merged.geom_type == "Polygon"].copy()
    merged["geometry"] = merged.geometry.simplify(tolerance, preserve_topology=True)
    out = merged[~merged.is_empty].to_crs(SOURCE_CRS)
    out["geometry"] = shapely.set_precision(out.geometry.values, WEB_GRID_DEG)
    out = out[~out.is_empty & out.is_valid]
    return out.reset_index(drop=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--data-dir", type=Path, help="folder holding the four GeoJSON exports")
    parser.add_argument("--out", type=Path, default=Path("calgary_priority_zones_final.geojson"))
    parser.add_argument("--zones", type=Path, help="skip the build and start from this zones file")
    parser.add_argument("--web-out", type=Path, help="also write the lighter copy for the site's map here")
    parser.add_argument("--web-tolerance", type=float, default=WEB_TOLERANCE_M, help="simplification in metres")
    args = parser.parse_args(argv)

    if args.zones:
        if not args.web_out:
            parser.error("--zones only makes sense with --web-out")
        write_web_copy(gpd.read_file(args.zones).to_crs(WORK_CRS), args.web_out, args.web_tolerance)
        return 0
    if not args.data_dir:
        parser.error("give --data-dir to build the zones, or --zones with --web-out")

    missing = [name for name, *_ in DATASETS.values() if not (args.data_dir / name).is_file()]
    if missing:
        parser.error("missing in --data-dir: " + ", ".join(missing) + " (see README.md for the downloads)")

    started = time.time()
    layers = {}
    for key, (name, _, title) in DATASETS.items():
        layers[key] = clean(gpd.read_file(args.data_dir / name))
        print(f"{title}: {len(layers[key]):,} features")

    zones = build(layers)
    zones.to_file(args.out, driver="GeoJSON")
    print(f"\nWrote {len(zones):,} features to {args.out} in {time.time() - started:.0f} s")
    print(zones["priority"].value_counts().reindex([HIGH, MEDIUM, LOW]).to_string())
    print()
    print(area_table(zones).to_string())
    if args.web_out:
        write_web_copy(zones, args.web_out, args.web_tolerance)
    return 0


def write_web_copy(zones: gpd.GeoDataFrame, path: Path, tolerance: float) -> None:
    web = web_copy(zones, tolerance)
    web.to_file(path, driver="GeoJSON", COORDINATE_PRECISION=5)
    full = zones.dissolve(by="priority").geometry.area
    light = web.to_crs(WORK_CRS).dissolve(by="priority").geometry.area
    change = ", ".join(f"{name.split()[0]} {light[name] / full[name] - 1:+.1%}" for name in full.index)
    print(f"\nWrote {len(web):,} pieces to {path} ({path.stat().st_size / 1e6:.1f} MB); area vs full: {change}")


if __name__ == "__main__":
    sys.exit(main())
