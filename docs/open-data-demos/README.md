# Open-data demo case studies

Three demo case studies built on City of Calgary open data. Each is published on the
site with a **Demo** label (`CaseStudy.is_demo`): illustrative projects on real public
data, not work done for a client.

| Folder | Case study | Dataset |
|---|---|---|
| `transit-ridership/` | Forecasting Calgary Transit Ridership After the Pandemic Reset | `iema-jbc4` |
| `311-channels/` | Which Channel Works Best? Attribution Lessons from Calgary's 311 Requests | `iahh-g8bj` |
| `business-licences/` | Reading a Customer Base from One Snapshot: Calgary's Business Licences | `vdjc-pybd` |

Each folder holds:

- `build.py`: downloads the data (or reuses the cached snapshot), computes every figure
  quoted in the write-up into `results.json`, and draws the charts twice: in English in
  `figures/` and in French in `figures/fr/` (chart text is in the script's `TEXT` table).
- `inputs/`: the cached, gzipped snapshot and the query that produced it.
- `content.md`: the write-up (the case study's Markdown content).
- `case_study.json`: title, slug, summary, excerpt, SEO fields, tags, category, and the
  figures with their captions and alt text. `replaces` names the older illustrative case
  study it supersedes.

`common.py` holds the shared download and chart-style helpers.

## Rebuild the analysis

The scripts need pandas, NumPy and matplotlib, which are not in the site's runtime
requirements. Use any Python 3.11+ environment that has them:

```
python docs/open-data-demos/transit-ridership/build.py            # cached snapshot
python docs/open-data-demos/transit-ridership/build.py --refresh  # download again
```

After a refresh, check `results.json` against the numbers in `content.md` before
publishing: the text quotes them and is not regenerated.
