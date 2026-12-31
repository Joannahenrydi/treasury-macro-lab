import unittest
import pandas as pd
import numpy as np
from regimes import align, classify, holm, contrast, STATES


class Regimes(unittest.TestCase):
    def test_states_and_ties(self):
        self.assertEqual(
            classify(np.array([0, 1, 1, -1]), np.array([1, 1, 0, -1])).tolist(), STATES
        )

    def test_release_lag(self):
        days = pd.bdate_range("2025-01-01", periods=8)
        f = pd.DataFrame({"state": ["a", "b"]}, index=days[[0, 3]])
        self.assertEqual(align(f, days).state.iloc[2:].tolist(), list("aaabbb"))

    def test_holm(self):
        np.testing.assert_allclose(
            holm([0.02, 0.01, 0.8, 0.03]), [0.06, 0.04, 0.8, 0.06]
        )

    def test_sparse(self):
        frame = pd.DataFrame(
            dict(release=np.arange(9), state=list("aaaabbbbb"), active=np.arange(9))
        )
        self.assertTrue(np.isnan(contrast(frame, "a", "b")).all())

    def test_reconcile(self):
        rows = pd.read_csv("regimes.csv")
        c = pd.read_csv("controls.csv").query("book=='C'").set_index("period")
        for period, g in rows.groupby("period"):
            self.assertAlmostEqual(
                g.gap_contribution_pp.sum(), c.loc[period, "active_pp"], places=5
            )
            self.assertEqual(g.days.sum(), 998 if period == "test" else 4255)
