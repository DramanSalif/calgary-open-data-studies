"""Checks for build_priority_zones.py on small hand-made shapes (run with pytest).

Squares are in metres (EPSG:26912), so a 10 x 10 box is 100 m².
"""
import geopandas as gpd
import pandas as pd
import pytest
from shapely.geometry import box

import build_priority_zones as bz


def layer(rows, **columns):
    return gpd.GeoDataFrame(columns, geometry=rows, crs=bz.WORK_CRS)


def make_layers(**overrides):
    layers = {
        "not_maintained": layer([box(0, 0, 10, 10)]),
        "maintained": layer([box(100, 0, 110, 10)]),
        "impervious": layer([box(200, 0, 210, 10), box(300, 0, 310, 10)],
                            surface_type=["Parking Pad", "Roofs"]),
        "land_cover": layer([box(400, 0, 410, 10), box(500, 0, 510, 10), box(600, 0, 610, 10)],
                            lc_cat=["Forest", "Grassland", "Water"]),
    }
    layers.update(overrides)
    return {key: bz.clean(gdf) for key, gdf in layers.items()}


def area(zones, priority):
    return round(zones[zones.priority == priority].geometry.area.sum(), 6)


def test_each_rule_classes_its_land():
    zones = bz.build(make_layers())
    assert area(zones, bz.HIGH) == 200      # unmaintained bed + parking pad
    assert area(zones, bz.LOW) == 200       # maintained bed + forest
    assert area(zones, bz.MEDIUM) == 100    # grassland
    assert len(zones) == 5                  # roofs and water are not classed


def test_high_wins_over_low_and_low_over_medium():
    land = layer([box(0, 0, 20, 10), box(0, 0, 30, 10)], lc_cat=["Forest", "Shrubland"])
    zones = bz.build(make_layers(
        not_maintained=layer([box(0, 0, 10, 10)]),
        maintained=layer([box(1000, 0, 1010, 10)]),
        impervious=layer([box(2000, 0, 2010, 10)], surface_type=["Roofs"]),
        land_cover=land,
    ))
    assert area(zones, bz.HIGH) == 100      # 0-10 stays high
    assert area(zones, bz.LOW) == 200       # forest keeps 10-20, plus the maintained bed
    assert area(zones, bz.MEDIUM) == 100    # shrubland keeps only 20-30


def test_high_priority_pieces_are_kept_as_given():
    zones = bz.build(make_layers(   # two 1 km squares overlapping by half
        not_maintained=layer([box(0, 0, 1000, 1000)]),
        impervious=layer([box(500, 0, 1500, 1000)], surface_type=["Paved Areas Or Paved Parking Lots"]),
    ))
    assert len(zones[zones.priority == bz.HIGH]) == 2
    assert bz.area_table(zones).loc[bz.HIGH, "area_km2"] == 1.5   # the overlap counts once


def test_order_matches_the_published_layer():
    zones = bz.build(make_layers())
    assert list(zones.priority) == [bz.HIGH, bz.HIGH, bz.LOW, bz.LOW, bz.MEDIUM]


def test_erase_matches_erasing_with_one_polygon():
    target = layer([box(0, 0, 50, 50), box(60, 0, 90, 30)])
    masks = layer([box(10, 10, 20, 20), box(40, 40, 70, 70), box(80, 0, 100, 10)])
    fast = bz.erase(target, masks)
    slow = gpd.overlay(target, gpd.GeoDataFrame(geometry=[masks.union_all()], crs=bz.WORK_CRS),
                       how="difference")
    assert len(fast) == len(slow)
    for a, b in zip(fast.geometry, slow.geometry):
        assert a.symmetric_difference(b).area < 1e-9


def test_slivers_are_dropped():
    zones = bz.build(make_layers(not_maintained=layer([box(0, 0, 10, 10), box(50, 0, 50.5, 1)])))
    assert len(zones[zones.priority == bz.HIGH]) == 2   # the 0.5 m² sliver is gone


def test_reprojects_from_the_portal_crs():
    lonlat = gpd.GeoDataFrame(geometry=[box(-114.07, 51.04, -114.069, 51.041)], crs=None)
    cleaned = bz.clean(lonlat)
    assert cleaned.crs == bz.WORK_CRS
    assert 7_000 < cleaned.geometry.area.iat[0] < 8_000    # about 70 m x 111 m


def test_a_missing_column_stops_the_build():
    with pytest.raises(SystemExit, match="surface_type"):
        bz.build(make_layers(impervious=layer([box(0, 0, 1, 1)], kind=["Parking Pad"])))


def test_missing_files_are_named(tmp_path, capsys):
    with pytest.raises(SystemExit):
        bz.main(["--data-dir", str(tmp_path)])
    assert "Citywide_Land_Cover_20250907.geojson" in capsys.readouterr().err


def test_end_to_end_writes_the_layer(tmp_path):
    data = tmp_path / "data"
    data.mkdir()
    shapes = make_layers()
    raw = {
        "not_maintained": shapes["not_maintained"],
        "maintained": shapes["maintained"],
        "impervious": shapes["impervious"],
        "land_cover": shapes["land_cover"],
    }
    for key, (name, *_) in bz.DATASETS.items():
        raw[key].to_crs(bz.SOURCE_CRS).to_file(data / name, driver="GeoJSON")
    out = tmp_path / "zones.geojson"
    assert bz.main(["--data-dir", str(data), "--out", str(out)]) == 0
    zones = gpd.read_file(out)
    assert sorted(zones.columns) == ["geometry", "priority"]
    assert pd.Series(zones.priority).value_counts().to_dict() == {bz.HIGH: 2, bz.LOW: 2, bz.MEDIUM: 1}


def test_web_copy_keeps_holes_and_area():
    # a gravel road around a field: a square ring, 1 km across and 20 m wide
    ring = box(0, 0, 1000, 1000).difference(box(20, 20, 980, 980))
    zones = gpd.GeoDataFrame({"priority": [bz.HIGH, bz.MEDIUM]},
                             geometry=[ring, box(20, 20, 980, 980)], crs=bz.WORK_CRS)
    web = bz.web_copy(zones).to_crs(bz.WORK_CRS)
    assert web.crs == bz.WORK_CRS and web.is_valid.all()
    high = web[web.priority == bz.HIGH].geometry.iat[0]
    assert len(high.interiors) == 1                       # the field stays a hole, not filled
    assert abs(high.area / ring.area - 1) < 0.01


def test_web_copy_merges_touching_pieces_of_a_class():
    zones = gpd.GeoDataFrame({"priority": [bz.LOW, bz.LOW, bz.LOW]},
                             geometry=[box(0, 0, 10, 10), box(10, 0, 20, 10), box(100, 0, 110, 10)],
                             crs=bz.WORK_CRS)
    assert len(bz.web_copy(zones)) == 2


def test_web_copy_only(tmp_path):
    zones = bz.build(make_layers())
    src = tmp_path / "zones.geojson"
    zones.to_file(src, driver="GeoJSON")
    out = tmp_path / "zones.web.geojson"
    assert bz.main(["--zones", str(src), "--web-out", str(out)]) == 0
    web = gpd.read_file(out)
    assert web.crs.to_epsg() == 4326 and sorted(web.columns) == ["geometry", "priority"]
