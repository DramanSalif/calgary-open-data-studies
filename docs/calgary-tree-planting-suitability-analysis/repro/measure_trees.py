"""Summarize the condition of City trees in each community district.

    python measure_trees.py

Writes inputs/tree_condition.csv, which build_repro.py turns into tree_health_score. Asks the
City's portal for totals per community (Public Trees, https://data.calgary.ca/d/tfs4-3wwa), so
nothing large is downloaded. The portal holds the current inventory: a later run can differ
from the committed file, which was made on 2026-12-28. Uses the standard library only.

Left out: stumps, shrubs, and trees rated 0% with no trunk size, which look unassessed.
"""
import csv
import json
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
URL = "https://data.calgary.ca/resource/tfs4-3wwa.json"
TREE = "asset_type='TREE' and tree_condition_rating_perc is not null"
UNRATED = "(tree_condition_rating_perc=0 and (dbh_cm=0 or dbh_cm is null))"


def per_community(where):
    query = {"$select": "comm_code,count(*) as n,avg(tree_condition_rating_perc) as mean",
             "$where": where, "$group": "comm_code", "$limit": 5000}
    with urllib.request.urlopen(f"{URL}?{urllib.parse.urlencode(query)}", timeout=120) as r:
        return {row["comm_code"]: (int(row["n"]), float(row["mean"])) for row in json.load(r) if "comm_code" in row}


def main():
    rated = per_community(f"{TREE} and not {UNRATED}")
    unrated = per_community(f"{TREE} and {UNRATED}")
    stumps = per_community("asset_type='STUMP' and tree_condition_rating_perc is not null")
    districts = json.loads((HERE / "inputs" / "community_districts.geojson").read_text(encoding="utf-8"))["features"]
    with open(HERE / "inputs" / "tree_condition.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["name", "rated_trees", "mean_condition_pct", "unrated_trees", "stumps"])
        for d in districts:
            name, code = d["properties"]["name"], d["properties"]["comm_code"]
            n, mean = rated.get(code, (0, 0.0))
            w.writerow([name, n, round(mean, 3) if n else "", unrated.get(code, (0,))[0], stumps.get(code, (0,))[0]])
    print("wrote inputs/tree_condition.csv")


if __name__ == "__main__":
    main()
