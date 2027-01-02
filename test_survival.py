import unittest
import numpy as np
from survival import pd, select


class SurvivalTests(unittest.TestCase):
    def test_endpoints(self):
        g = pd.read_csv("survival.csv")
        old = pd.read_csv("liquidity_grid.csv").query(
            "scenario=='Feedback' and buffer==20"
        )
        self.assertEqual(len(g), 588)
        for cash, mode in [(0, "prepay"), (20, "cash")]:
            x = g[(g.cash == cash) & (g.drag == 0)]
            y = old[old["mode"] == mode]
            np.testing.assert_allclose(x.pnl + 30, y.end_equity, atol=1e-8)
            np.testing.assert_allclose(x.sales, y.sales, atol=1e-8)

    def test_selection(self):
        g = pd.read_csv("survival.csv")
        for row in pd.read_csv("survival_forward.csv").itertuples():
            past = g[(g.drag == row.drag) & (g.year < row.year)]
            self.assertEqual(select(past, row.penalty), row.cash)

    def test_tie(self):
        x = pd.DataFrame(dict(cash=[1, 0], pnl=[1 + 1e-13, 1], sales=[0, 0]))
        self.assertEqual(select(x, 0), 0)
