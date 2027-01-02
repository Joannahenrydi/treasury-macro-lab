import unittest
from frontier import book, frontier, pd, np


class FrontierTests(unittest.TestCase):
    def test_flat(self):
        pnl, sales = book(np.zeros((1, 20, 2)), np.zeros((1, 20)), 60, 0, 10, 0, False)
        daily = 1 + 0.035 / 252
        cash = 10 * daily**20 - 0.12 / 252 * sum(daily**j for j in range(20))
        self.assertAlmostEqual(
            pnl[0],
            60 * (1 + 0.04 / 252) ** 20 + cash - 40 * (1 + 0.041 / 252) ** 20 - 30,
        )
        self.assertEqual(sales[0], 0)

    def test_hedge(self):
        moves = np.full((1, 20, 2), 0.001)
        w = np.zeros((1, 20))
        a = book(moves, w, 100, 1, 10, 0, True)
        b = book(moves, w, 100, 1, 10, 0.75, True)
        self.assertGreater(b[0][0], a[0][0])
        self.assertLess(b[1][0], a[1][0])

    def test_grid(self):
        g = pd.read_csv("frontier_grid.csv")
        self.assertEqual(len(g), 600)
        self.assertTrue((g.bonds + g.cash - g.repo == 30).all())
        for x in [g[g["sample"] == "Design"], g[g["sample"] == "Check"]]:
            f = frontier(x)
            self.assertTrue(f.eligible.all())
            for r in f.itertuples():
                self.assertFalse(
                    (
                        x.eligible
                        & (x.loss_es <= r.loss_es)
                        & (x.mean_pnl > r.mean_pnl)
                    ).any()
                )

    def test_locked_gains(self):
        moves = np.full((1, 20, 2), 0.001)
        w = np.zeros((1, 20))
        w[0, -1] = 0.15
        for locked in [True, False]:
            _, sales = book(moves, w, 100, 1, 5, 1, True, locked)
            self.assertEqual(sales[0] > 0, locked)
