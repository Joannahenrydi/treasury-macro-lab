import unittest
from research import inputs, signals, np


class Checks(unittest.TestCase):
    def test_parallel(self):
        shock = 50 / 10000
        self.assertAlmostEqual(1e8 * (-8 * shock + 75 * shock**2 / 2), -3906250)

    def test_timing(self):
        y, _, s = inputs()
        a, h = signals(y, s)
        i = y.index.searchsorted("2022-01-03")
        y.iloc[i:] += 0.03
        s.iloc[i:] += 3
        b, g = signals(y, s)
        for x, z in [(a, b), (h, g)]:
            np.testing.assert_allclose(x.iloc[: i + 2], z.iloc[: i + 2])
            self.assertFalse(x.iloc[i + 2 :].equals(z.iloc[i + 2 :]))


class Financing(unittest.TestCase):
    def test_weekend_accrual(self):
        from financing import threshold

        days = np.array([1, 3, 1]) / 365
        self.assertAlmostEqual(threshold(-0.03 * days, days), -0.03)

    def test_controls(self):
        import pandas as pd

        f = pd.read_csv("funding.csv")
        c = pd.read_csv("controls.csv")
        orig = pd.read_csv("results.csv")
        self.assertEqual(len(f), 7 * len(orig))
        self.assertTrue(
            (f.groupby(["period", "book"]).net_pct.diff().dropna() < 0).all()
        )
        for x in [f[f.spread_bp == 10], c]:
            np.testing.assert_allclose(x.net_pct, orig["net%"], atol=1e-6)
        benchmark = c[c.book == "Benchmark"].set_index("period").net_pct
        np.testing.assert_allclose(
            c.net_pct - c.period.map(benchmark),
            c.exposure_pp + c.active_pp,
            atol=2.1e-6,
        )
