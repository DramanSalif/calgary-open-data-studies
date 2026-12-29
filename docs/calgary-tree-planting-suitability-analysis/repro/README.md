# Reproducing the Calgary tree-planting artifacts

## TL;DR

Everything score-driven rebuilds from the CSVs committed in `inputs/`. Run, from anywhere:

```bash
python -m pip install "pandas==2.3.3" "numpy==2.3.4" "matplotlib==3.11.1"
python docs/calgary-tree-planting-suitability-analysis/repro/build_repro.py
```

No arguments needed and nothing outside the repository is read — `inputs/` holds the score
CSVs and `media/datasets/` holds the dashboard HTML shells. Verified on Python 3.13.2; the
pipeline has no RNG, so a second run is byte-identical to the first.

Outputs land next to this README (override with `--out-dir`).

`build_maps.py`, run after it, redraws the web map, the equity map and the figure thumbnails.

## Equity correction (2026-12-28)

`equity_score.csv`, as exported by the notebook, is wrong and is kept only for the record. Its
source file lists 38 communities twice (299 rows, 261 communities). The notebook's left join
therefore returned 351 rows for 313 communities, and it assigned the result back by position, so
most communities received another one's score. Replaying that step reproduces all 313 exported values.

`build_repro.py` now rebuilds the column from `inputs/calgary_equity_scores_by_community.csv`:

- it joins on the community name, averages duplicates and stops if the number of communities changes;
- the 52 communities the file does not cover keep "no data", and their equity weight is shared among
  the other seven factors in proportion;
- the old column survives as `equity_score_notebook_misaligned` in `scores_combined.csv`.

As an outside check, the corrected scores correlate
-0.83 with the City's [Calgary Equity Index](https://data.calgary.ca/d/xeek-u7v8) total score (higher
there = better off) over the 154 communities that match by name; the old ones -0.07 over 183.

## Canopy and land-cover correction (2026-12-28)

`canopy_cover_score.csv` and `land_cover_suitability_score.csv`, as exported, are wrong and are kept
only for the record. The notebook's `area_weighted_overlay(..., value_col=None)` was meant to return
the area covered in each community, but it returns the area-weighted mean size of the patches there.

`build_repro.py` rebuilds both from `inputs/land_measures.csv`, using the share of each community that
is covered. On every run it first replays the mistake and stops if that does not give the notebook's
scores (it does, to within 0.0027 and 0.0007). The old columns survive as `*_notebook_patch_size`.

`land_measures.csv` comes from `measure_land.py`, run on Tree Canopy 2022
([mn2n-4z98](https://data.calgary.ca/d/mn2n-4z98), 2.7 GB) and Citywide Land Cover
([as2i-6z3n](https://data.calgary.ca/d/as2i-6z3n), 512 MB for the pervious classes). The layers are too
large to commit.

## Tree-health correction (2026-12-28)

`tree_health_score.csv`, as exported, is kept only for the record. The City's inventory
([tfs4-3wwa](https://data.calgary.ca/d/tfs4-3wwa)) rates many stumps, and about 12,000 trees with no trunk
size, at 0%. The exported score rose where these were common, and communities without City trees got a
default of `0.3333`. The committed notebook does not contain the exact code that produced it.

`build_repro.py` rebuilds it from `inputs/tree_condition.csv` (made by `measure_trees.py`): the average
condition of living, assessed trees, inverted. Communities with fewer than 30 such trees (57) get "no
data". The old column survives as `tree_health_score_notebook`. Leaving out every 0% tree, or using a
minimum of 1 or 10 trees, gives the same top 12. **How "no data" is handled matters more:** with the average
score instead, the first four are SADDLE RIDGE INDUSTRIAL, 09O, STONEGATE LANDING and TWINHILLS.

Together, the four corrections moved communities by a mean of 64 ranks (max 280).

`final_community_rankings.csv` is the notebook's own table and still carries all four wrong columns.
`test_build_repro.py` covers the joins, the area-based scores, tree health and the missing-data rule.

## Provenance

`inputs/` is the notebook export of **2026-09-12**
(`last_updated_scores_&_results-20260912T134910Z`), which supersedes the 2026-09-07 export the
first version of this harness was built against. What changed between them:

| | 2026-09-07 export | 2026-09-12 export (current) |
|---|---|---|
| `tree_health_score` | constant `0.5` (notebook fallback) | varies — 265 distinct values |
| `canopy_cover_score` | not exported | present, 313 values |
| `priority_class` | 223 / 87 / 3 | 223 / 87 / 3 (unchanged) |
| Correlation heatmap | 8×8, `tree_health` row all-NaN | **9×9, no NaN rows** |

`inputs/` also carries two files the harness does not consume, kept for verification and
provenance:

- `final_community_rankings.csv` — the notebook's own merged 9-column table.
- `calgary-tree-planting-suitability-analysis.ipynb` — the source notebook, so the "notebook
  cell N" citations below and in the case study resolve to something a reader can open.

## What the inputs contain

Each `*_score.csv` is exactly `name` + one score column, **313 communities**, **no geometry and
no raw features**: `amenities`, `canopy_cover`, `composite`, `density_gap`, `equity`,
`land_cover_suitability`, `moisture`, `priority_zone`, `tree_health`.

`composite_score.csv` is the **notebook's own** composite — 7 factors, canopy_cover excluded
(that column simply didn't exist when the notebook's weights were set). `build_repro.py`
preserves it under `composite_score_notebook_7factor` in the output and verifies it against its
own formula (`LEGACY_WEIGHTS`) — max abs diff `1.67e-16` over 313 rows, still PASS.

**This harness computes a second, official composite that folds canopy_cover in** — see below.
Every downstream artifact (dashboards, sensitivity sweeps, the heatmap, `priority_class`
filtering) uses that one, exposed as `composite_score`.

## Why canopy cover is in the composite

The 2026-09-07 export shipped without `canopy_cover_score.csv`; the 2026-09-12 export includes
it, but the notebook's original weights predate the column and so never reference it — it rode
along in the correlation heatmap only, contributing nothing to the ranking. That's a modelling
gap, not a data gap: canopy cover — how much tree canopy a community already has — is exactly
the kind of signal a *planting suitability* score should weigh, and the case study now folds
it in.

**Weighting.** `canopy_cover_score` and `density_gap_score` both measure canopy shortfall, from
different angles — one an inverted absolute coverage figure, the other a gap to a target
density. The original `density_gap` weight (0.20) is split evenly between the two (0.10 each);
every other weight is unchanged:

| Factor | Old weight | New weight |
|---|---:|---:|
| `tree_health` | 0.20 | 0.20 |
| `density_gap` | 0.20 | **0.10** |
| `canopy_cover` | — | **0.10** (new) |
| `priority_zone` | 0.15 | 0.15 |
| `land_cover_suitability` | 0.15 | 0.15 |
| `equity` | 0.15 | 0.15 |
| `amenities` | 0.10 | 0.10 |
| `moisture` | 0.05 | 0.05 |
| **Sum** | **1.00** | **1.00** |

This is a defensible split, not the only one — see `WEIGHTS` at the top of `build_repro.py` to
try another.

**What it changes.** Mean composite moves from 0.6678 (7-factor) to **0.6597** (0.4507-0.8989), and
the ranking is 96.8% Spearman-consistent with the 7-factor version (mean rank shift 14 places). Leafy
communities drop the most:

| Community | Tree cover | `canopy_cover_score` | 7-factor rank | 8-factor rank |
|---|---:|---:|---:|---:|
| 06B | 44.4% | 0.000 | 106 | 287 |
| OSPREY HILL | 29.4% | 0.339 | 97 | 224 |
| 01C | 18.9% | 0.574 | 116 | 194 |

**Correlation with the composite** is `0.530` for the 7-factor version and `0.665` with canopy
weighted in.

## Limitations of this harness

1. **The equity file is a derived table.** It holds an average score per community; the steps that
   produced it from the City's index are not recorded.
2. **The upstream geospatial pipeline is not reproducible from this repo.** `build_repro.py`
   starts from the notebook's *exported scores*. Rebuilding those scores from raw data needs the
   notebook plus source layers that are not committed (see below).
3. **The source layers are not pinned to portal versions.** The notebook reads local downloads —
   `community_boundaries.geojson`, `Public_Trees_20250906.geojson`,
   `Tree_Canopy_2022_20260807.geojson`, `Citywide_Land_Cover.geojson`,
   `calgary_priority_zones_final.geojson`, `calgary_equity_scores_by_community.csv`,
   `Parks_Administrative_Boundaries.geojson`, `Schools.geojson`, `ward_boundaries.geojson`.
   It records no data.calgary.ca resource IDs and no download dates beyond what is embedded in
   two of the filenames, so an exact re-download cannot be guaranteed.
4. **The canopy weight (0.10) is a judgment call, not a derived value.** Splitting
   `density_gap`'s weight evenly was the most defensible option available without re-deriving
   the whole weighting scheme, but it wasn't fit to data. Treat the exact split as tunable.

## Data-quality caveats in the current export

These are properties of the data, not of the harness, and they qualify how the scores read:

- **`land_cover_suitability_score` counts all pervious land**, including farmland, airport grass and
  water.
- **`moisture_score` is a 4-value zoning heuristic** (0.2 / 0.4 / 0.6 / 0.9), and
  `priority_zone_score` is an area-weighted category assignment (High 1.0 / Medium 0.6 / Low 0.3).
  Neither is a min-max normalization of a measured surface.

## Per-artifact verdict

| Artifact | Rebuildable? | Notes |
|---|---|---|
| `rank_sensitivity.png` | ✅ | notebook cell 12 — tree-health sweep, now a live sweep, no longer flat |
| `score_weighting_sensitivity.png` | ✅ | notebook cell 10 |
| `equity_rank_sensitivity.png` | ✅ | notebook cell 16 |
| `equity_score_sensitivity.png` | ✅ | notebook cell 17 |
| `all_scores_correlation_heatmap.png` | ✅ | full 9×9 now that `canopy_cover_score.csv` ships |
| `calgary_planting_priority_dashboard.html` | ✅ | shell from `media/datasets/`; inline `rawData` + `corrData` regenerated (88 rows; `corrData` is 6×6, canopy included) |
| `calgary_tree_dashboard.html` | ✅ | needs `priority_class`, derived from `priority_zone_score` |
| `calgary_tree_suitability_dashboard.html` | ✅ | as above |
| `Stakeholder_Executive_Summary.html` | ✅ | shell reused; inline `raw` regenerated |
| `equity_score_choropleth_1.png` | ✅ | `build_maps.py`; boundaries in `inputs/community_districts.geojson` |
| `composite_score_map.html` | ✅ | `build_maps.py`; same colours as the notebook's folium map |
| Figure thumbnails | ✅ | `build_maps.py`: `critical_need_communities.png`, `full_ranked_suitability_summary.png`, `priority_class_breakdown_dashboard.png` |
| `calgary_combined_maps.gif` | ❌ | moisture and priority-zone maps; no generator saved. Not affected by the equity correction |

## Files produced

`rank_sensitivity.png`, `score_weighting_sensitivity.png`, `equity_rank_sensitivity.png`,
`equity_score_sensitivity.png`, `all_scores_correlation_heatmap.png`,
`calgary_planting_priority_dashboard.html`, `calgary_tree_dashboard.html`,
`calgary_tree_suitability_dashboard.html`, `Stakeholder_Executive_Summary.html`,
`scores_combined.csv` (all 9 raw scores merged on `name`, plus `composite_score_notebook_7factor`,
the official 8-factor `composite_score`, and derived `priority_class`), and
`scores_for_dashboard.json`.

Nothing under `media/datasets/` or `inputs/` is modified.

## Tunables (top of `build_repro.py`)

- `WEIGHTS` — the current 8 composite weights (canopy_cover included, see above)
- `LEGACY_WEIGHTS` — the notebook's original 7 weights, used only to verify
  `composite_score.csv` against its own formula
- `WEIGHT_VARIATIONS` — sensitivity sweep points `[0.05 … 0.30]`
- `PRIORITY_HIGH_MIN` / `PRIORITY_MEDIUM_MIN` — `priority_class` cutoffs on `priority_zone_score`
- `PRIORITY_DASHBOARD_MIN_COMPOSITE` — composite cutoff for the priority dashboard (88 rows)

## Tree cover and social need

`compare_tree_cover.py` compares tree cover across four groups of established residential communities,
from lowest to highest social need, and draws `tree-cover-by-need.png`. Of the 177 such communities, the
38 without equity data are left out. The result is a pattern, not an explanation of its cause.

![Tree cover by level of social need](tree-cover-by-need.png)

## Checking the equity scores

`check_equity.py` compares the equity scores, before and after the fix, with the City's Calgary Equity
Index and draws `before-and-after-check.png`. It covers the 154 communities that match by name. The scores
derive from this index, so the check shows that they reached the right communities, not that the index is right.

![Equity scores against the City index, before and after the fix](before-and-after-check.png)
