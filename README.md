# Calgary open-data studies

Code, inputs and results behind four studies built on City of Calgary open data by
Dramane Salifou, [Synaptiq Atelier](https://synaptiqatelier.com).

This is independent work. It was not commissioned or endorsed by the City of Calgary.

| Study | Question | Folder |
|---|---|---|
| Tree-planting suitability | Which of 313 community districts should get trees first? | [`docs/calgary-tree-planting-suitability-analysis/repro`](docs/calgary-tree-planting-suitability-analysis/repro) |
| Planting priority zones | Which land would benefit most from planting? (feeds the study above) | [`docs/logical-framework`](docs/logical-framework) |
| 311 channels | Is the 311 app really slower than the phone? | [`docs/open-data-demos/311-channels`](docs/open-data-demos/311-channels) |
| Transit ridership | Which forecast holds up after the pandemic? | [`docs/open-data-demos/transit-ridership`](docs/open-data-demos/transit-ridership) |
| Business licences | What can one snapshot say about a customer base? | [`docs/open-data-demos/business-licences`](docs/open-data-demos/business-licences) |

The 311, transit and licence studies are demos of method on real public data.

## Run it

```bash
pip install pandas==2.3.3 numpy==2.3.4 matplotlib==3.11.1
python docs/calgary-tree-planting-suitability-analysis/repro/build_repro.py
python docs/open-data-demos/transit-ridership/build.py
python docs/open-data-demos/311-channels/build.py
python docs/open-data-demos/business-licences/build.py
python docs/open-data-demos/transit-ridership/pass_mix.py   # the mix of transit passes, 2014 to 2024
```

These use the cached inputs in the repository. The priority zones need larger downloads: see
[their README](docs/logical-framework/README.md).

**What is not reproducible here:** most of the tree study starts from exported factor scores. The
notebook that made them is included, but the raw map layers it read are not. Four of its factors were
wrong and are corrected in the build: see the study's README.

## Licence

Code: MIT (see `LICENSE`). Data: contains information licensed under the
Open Government Licence – City of Calgary.
