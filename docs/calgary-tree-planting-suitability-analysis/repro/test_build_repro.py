"""Run with: python -m unittest test_build_repro   (needs pandas, numpy, matplotlib)"""
import contextlib
import io
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

import build_repro as b


class EquityJoinTests(unittest.TestCase):
    def rebuild(self, names, source):
        df = pd.DataFrame({"name": names, "equity_score": 0.5})
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
            pd.DataFrame(source, columns=["CommunityName", "AverageEquityScore"]).to_csv(Path(d) / b.EQUITY_SOURCE, index=False)
            return b.rebuild_equity(df, d)

    def test_duplicates_do_not_shift_scores(self):
        out = self.rebuild(["A", "B", "C", "D"], [("a", 10), ("A", 20), ("B", 5), ("D", 25)])
        self.assertEqual(out["name"].tolist(), ["A", "B", "C", "D"])
        np.testing.assert_allclose(out["equity_score"], [0.5, 0.0, np.nan, 1.0])

    def test_unknown_or_ambiguous_names_stop_the_run(self):
        for names, source in ((["A"], [("A", 1), ("Z", 2)]), (["A B", "AB"], [("AB", 1)])):
            with self.assertRaises(SystemExit):
                self.rebuild(names, source)

    def test_missing_factor_shares_its_weight(self):
        df = pd.DataFrame({"x": [1.0, 1.0], "y": [0.0, 0.0], "z": [0.0, np.nan]})
        score = b.weighted_composite(df, {"x": 0.5, "y": 0.25, "z": 0.25}, {k: k for k in "xyz"})
        np.testing.assert_allclose(score, [0.5, 2 / 3])


class LandScoreTests(unittest.TestCase):
    def rebuild(self, patch):
        df = pd.DataFrame({"name": ["A", "B", "C"], "canopy_cover_score": [1.0, 0.0, 0.5], "land_cover_suitability_score": [0.0, 1.0, 0.5]})
        land = pd.DataFrame({"name": ["C", "A", "B"], "area_m2": 100.0, "canopy_m2": [40.0, 0.0, 20.0], "pervious_m2": [40.0, 0.0, 20.0],
                             "canopy_mean_patch_m2": patch, "pervious_mean_patch_m2": patch})
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
            land.to_csv(Path(d) / b.LAND_SOURCE, index=False)
            return b.rebuild_land_scores(df, d)

    def test_scores_use_the_area_covered(self):
        out = self.rebuild([5.0, 0.0, 10.0])
        np.testing.assert_allclose(out["canopy_cover_score"], [1.0, 0.5, 0.0])
        np.testing.assert_allclose(out["land_cover_suitability_score"], [0.0, 0.5, 1.0])

    def test_measures_from_other_layers_stop_the_run(self):
        with self.assertRaises(SystemExit):
            self.rebuild([9.0, 0.0, 10.0])


class TreeHealthTests(unittest.TestCase):
    def test_poor_condition_scores_high_and_few_trees_mean_no_data(self):
        df = pd.DataFrame({"name": ["A", "B", "C", "D"], "tree_health_score": 0.5})
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
            pd.DataFrame({"name": ["D", "C", "B", "A"], "rated_trees": [0, 5, 40, 30],
                          "mean_condition_pct": [None, 10, 40, 70]}).to_csv(Path(d) / b.TREE_SOURCE, index=False)
            out = b.rebuild_tree_health(df, d)
        np.testing.assert_allclose(out["tree_health_score"], [0.0, 1.0, np.nan, np.nan])


class CommittedScoresTests(unittest.TestCase):
    def test_scores_match_the_equity_source(self):
        df = pd.read_csv(Path(b.HERE) / "scores_combined.csv").set_index("name")
        src = pd.read_csv(Path(b.HERE) / "inputs" / b.EQUITY_SOURCE)
        self.assertEqual((len(df), int(df["equity_score"].notna().sum())), (313, 261))
        raw = src.groupby(src["CommunityName"].map(b.community_key))["AverageEquityScore"].mean()
        expected = df.index.map(b.community_key).map((raw - raw.min()) / (raw.max() - raw.min()))
        np.testing.assert_allclose(df["equity_score"], expected.astype(float))


if __name__ == "__main__":
    unittest.main()
