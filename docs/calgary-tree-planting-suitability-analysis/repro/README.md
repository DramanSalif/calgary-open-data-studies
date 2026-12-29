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

**Map-shaped artifacts still cannot be rebuilt** — see Limitations below.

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

**What actually changed.** Mean composite moves from 0.5555 (7-factor) to **0.5683** (0.3242–
0.7512), and the ranking is 96.6% Spearman-consistent with the 7-factor version (mean rank shift
15 places, out of 313). But that average hides where the real movement is: `canopy_cover_score`
sits at an artificial-looking ~0.99 ceiling for the large majority of communities (see
[Data-quality caveats](#data-quality-caveats-in-the-current-export)) — 298 of 313 score above
0.9 — so for those it changes almost nothing. For the **15 communities below that ceiling**,
folding canopy in is not cosmetic:

| Community | `canopy_cover_score` | Old rank (7-factor) | New rank (8-factor) |
|---|---:|---:|---:|
| 01C | 0.000 | 46 | 238 |
| 06B | 0.026 | 13 | 114 |
| OSPREY HILL | 0.492 | 3 | 16 |
| 01H | 0.500 | 168 | 263 |
| MEDICINE HILL | 0.111 | 229 | 307 |
| SCARBORO | 0.990 | 163 | 85 |

OSPREY HILL is the case in point for this case study specifically: it was #3 under the old
formula on the strength of a maximal density gap, tree health and priority zone — but it
actually carries meaningfully more existing canopy than its peers (`canopy_cover_score` 0.492
against a ~0.99 median), and the 8-factor composite demotes it to #16, out of the critical-need
set. SETON (canopy_cover_score 1.000) takes its place in the top ten instead.

**Correlation with the composite** moves from `-0.003` (excluded) to `0.181` (included) — modest,
consistent with a factor that is genuinely informative for a small subset of communities and
uninformative for the rest.

## Limitations of this harness

1. **Maps need geometry.** `composite_score_map.html` (notebook cell 21, folium),
   `equity_score_choropleth_*.png` and `calgary_combined_maps.gif` require
   `community_boundaries.geojson` reprojected to EPSG:32611 and joined on `name`. Not derivable
   from the score CSVs. The choropleth PNG and the GIF have no generator saved anywhere in the repo.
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

- **`canopy_cover_score` sits at an artificial-looking ceiling for most communities.** Mean
  0.973, median 0.9988, 25th percentile 0.9939 — 298 of 313 communities (95%) score above 0.9.
  Only 15 communities fall meaningfully below it (see table above), and those are exactly the
  ones the composite re-ranks once canopy is weighted in. Likely an artifact of the inversion +
  min-max step compressing most of the distribution against its ceiling.
- **`tree_health_score` retains a fallback cluster.** 47 of 313 communities (15%) sit at exactly
  `0.3333`, including six of the current top 10. Median 0.247; only 3 communities reach 1.0.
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
| `calgary_planting_priority_dashboard.html` | ✅ | shell from `media/datasets/`; inline `rawData` + `corrData` regenerated (11 rows; `corrData` is 6×6, canopy included) |
| `calgary_tree_dashboard.html` | ✅ | needs `priority_class`, derived from `priority_zone_score` |
| `calgary_tree_suitability_dashboard.html` | ✅ | as above |
| `Stakeholder_Executive_Summary.html` | ✅ | shell reused; inline `raw` regenerated |
| `equity_score_choropleth_1.png` | ❌ | needs community polygon geometry |
| `composite_score_map.html` | ❌ | folium choropleth — needs geometry |
| `calgary_combined_maps.gif` | ❌ | needs rendered map frames / geometry |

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
- `PRIORITY_DASHBOARD_MIN_COMPOSITE` — composite cutoff for the priority dashboard (11 rows)
