# Planting priority zones

`build_priority_zones.py` builds `calgary_priority_zones_final.geojson`, the layer behind the
tree study's `priority_zone_score`. It combines four City of Calgary open datasets and classes
the land they cover as high, medium or low priority for new planting.

These zones were built for this study. They are not a City designation.

## The rules

| Priority | Land | Why |
|---|---|---|
| **High** | Planting beds the City does not maintain | Already set aside for planting but neglected, so bringing them back is a quick, visible gain. |
| **High** | Parking pads, paved areas and parking lots, gravel roads and areas | Hot, hard, treeless ground, where trees do the most against urban heat and stormwater runoff. Planting here often means removing pavement, the costliest kind of planting: the zones measure benefit, not cost. |
| **Medium** | Grassland and shrubland | Open, permeable ground that can take trees, but already offers some green cover. |
| **Low** | Forest | Existing canopy, to be protected rather than planted over. |
| **Low** | Planting beds the City maintains | Already green and looked after, so new effort does more elsewhere. |

Where layers overlap, **high wins over low, and low over medium**. For example, a neglected bed
inside a forest counts as high, and a maintained bed on grassland counts as low. Land that none
of the rules cover, such as buildings and water, is left out.

`priority_zone_score` then turns the zones into one number per community district: the
area-weighted mix of zones inside it, with high 1.0, medium 0.6 and low 0.3.

## Data

Download each dataset as GeoJSON from the City of Calgary Open Data Portal and save it in one
folder under the file name shown. The dates in the names are the versions the published layer
was built from. The portal only serves the current version, so a new download may differ a little.

| Dataset | Portal page | Save as | Field used |
|---|---|---|---|
| Planting Beds (Maintained as per LMA) | <https://data.calgary.ca/d/i89d-xgp7> | `Planting_Beds_(Maintained_as_per_LMA)_20250907.geojson` | all features |
| Planting Beds (Not Maintained) | <https://data.calgary.ca/d/jccd-g9r2> | `Planting_Beds_(Not_Maintained)_20250907.geojson` | all features |
| Citywide Land Cover | <https://data.calgary.ca/d/as2i-6z3n> | `Citywide_Land_Cover_20250907.geojson` | `lc_cat` |
| Impervious Surface 2021 | <https://data.calgary.ca/d/rgsu-3v7u> | `Impervious_Surface_2021_20250906.geojson` | `surface_type` |

Land cover and impervious surface are large (about 545,000 and 962,000 polygons). The build uses
only a few of their categories, so you can download just those through the portal's API. This
gives the same result and is about a tenth of the size:

```
https://data.calgary.ca/resource/as2i-6z3n.geojson?$where=lc_cat in ('Forest','Grassland','Shrubland')
https://data.calgary.ca/resource/rgsu-3v7u.geojson?$where=surface_type in ('Parking Pad','Paved Areas Or Paved Parking Lots','Roads Gravel Or Gravel Areas')
```

The API returns at most 50,000 rows per request, so page through with `$limit=50000&$offset=…`
and `$order=:id`, then merge the pages into one file.

Contains information licensed under the Open Government Licence – City of Calgary.

## Running it

```
pip install geopandas
python build_priority_zones.py --data-dir path/to/data --out calgary_priority_zones_final.geojson
```

The script reprojects everything to NAD83 / UTM zone 12N (EPSG:26912) so that areas are in
square metres. It repairs invalid shapes and drops slivers under 1 m². It prints the feature
count and the area of each class. The output has a single `priority` column. High-priority
pieces are kept as they come from the source layers, so two of them can overlap. The area table
dissolves each class first, so an overlap is counted once.

The site's map loads a lighter copy, about 45 MB instead of 314 MB. To make it from the build,
add `--web-out`:

```
python build_priority_zones.py --data-dir path/to/data --web-out zones.web.geojson
python build_priority_zones.py --zones calgary_priority_zones_final.geojson --web-out zones.web.geojson
```

The second line starts from an existing zones file. The copy merges each class, simplifies
every polygon on its own by 2 m, keeping its holes, and rounds coordinates to about a metre.
Each class's area stays within 1% of the full layer, and the script prints the difference. An
earlier copy, simplified without keeping holes, filled whole neighbourhoods where a gravel road
enclosed open land, and showed 191 km² of high priority instead of 81. Always check the printed
areas before publishing a new copy.

To run the checks, which use small hand-made shapes and no downloads: `pytest test_build_priority_zones.py`

## Where it came from

`cy-planting-priority-zones.ipynb` is the original Colab notebook, kept as a record. It tries
several versions of the rules. The published layer comes from its cell 52, with the loading
steps of cell 20, and this script follows that run's rules and steps. Later cells try another rule
(grassland with more than 100 m² of hard surface counts as high), which the published layer
does **not** use.

One deliberate difference: the notebook erased overlaps using a single citywide polygon, which
took close to two hours. The script splits that polygon into its parts so the overlay can use a
spatial index. The resulting shapes are the same, and the checks test this.
