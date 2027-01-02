import unittest
from liquidity import settle, np, pd


class FundingTests(unittest.TestCase):
    def test_margin_multiplier(self):
        v, d, c, m, call, paid, sale, loss = settle(100, 96, 0, 0.05, impact=0)
        self.assertAlmostEqual(sale, 1 / (0.05 - 0.0001))
        self.assertAlmostEqual(v - d, 4 - loss)

    def test_roll_and_margin(self):
        v, d, c, m, call, paid, sale, loss = settle(100, 95, 10, 0.08, 0.9)
        self.assertAlmostEqual(call, 9.5)
        self.assertAlmostEqual(m, 3)
        self.assertEqual(sale, 0)
        self.assertAlmostEqual(v - d + c, 15)

    def test_exhaustion(self):
        v, d, c, *rest = settle(80, 90, 0, 0.05)
        self.assertAlmostEqual(v, 0)
        self.assertGreater(d, 10)

    def test_budget(self):
        g = pd.read_csv("liquidity_grid.csv")
        b = pd.read_csv("liquidity_budget.csv")
        self.assertEqual(len(g), 2016)
        np.testing.assert_allclose(b.prior_max[1:], b.Feedback.cummax()[:-1])
        for row in b.itertuples():
            x = g[
                (g.year == row.year)
                & (g.scenario == "Feedback")
                & (g["mode"] == "cash")
            ]
            self.assertEqual(x[x.sale_days == 0].buffer.min(), row.Feedback)
