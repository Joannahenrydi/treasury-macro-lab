import unittest
import pandas as pd
import numpy as np


class HistoryTests(unittest.TestCase):
    def test_windows(self):
        d = pd.read_csv("history_curve.csv", parse_dates=["start", "end"])
        np.testing.assert_allclose(d.exposure + d.remainder, d.gap, atol=2e-8)
        self.assertTrue(
            (
                (d.end.dt.year - d.start.dt.year) * 12
                + d.end.dt.month
                - d.start.dt.month
                + 1
                == 12 * d.years
            ).all()
        )
        x = d.query("rule=='proxy' and years==4")
        self.assertEqual(len(x), 565)
        up = x[(x.bp10 > 0) & (x.end.dt.month == 12)]
        self.assertEqual(
            up[(2025 - up.end.dt.year) % 4 == 0].end.dt.year.tolist(), [1981, 2025]
        )
        self.assertEqual(len(x[x.bp10 > 0]), 185)
