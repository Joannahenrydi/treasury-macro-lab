import unittest
import numpy as np
import pandas as pd
from optimize import GRID, T, SCENARIOS, FEE, select, path


class HedgeOptimization(unittest.TestCase):
    def setUp(self):
        self.w = np.array([0.25, 0.45, 0.30])
        self.x = np.random.default_rng(11).normal(size=(260, 3)) * [0.001, 0.002, 0.005]

    def test_exhaustive(self):
        self.assertEqual(len(np.unique(GRID, axis=0)), 66)
        old = np.array([0.1, 0.04, 0.0])
        x = self.x[:252]
        orders = select(self.w, x, old)
        np.testing.assert_allclose(orders[1:] @ T, 0.25 * (self.w @ T))

        def score(short):
            net = self.w - short
            daily = x @ net
            worst = -np.sort(daily)
            rc = np.array(
                [np.cov(daily, x[:, j] * net[j])[0, 1] for j in range(3)]
            ) / daily.var(ddof=1)
            return [
                daily.var(ddof=1),
                (worst[:6].sum() + 0.3 * worst[6]) / 6.3,
                -min(SCENARIOS @ net),
                daily.std(ddof=1) + FEE * abs(short - old).sum(),
                sum((rc - 1 / 3) ** 2),
            ]

        candidates = [score(0.25 * (self.w @ T) * g / T) for g in GRID]
        np.testing.assert_allclose(
            np.diag([score(s) for s in orders[2:]]), np.min(candidates, axis=0)
        )

    def test_cutoff(self):
        def first():
            return next(path([self.w], self.x, [253]))[0]

        initial = first()
        self.x[252:] += 1
        np.testing.assert_array_equal(first(), initial)

    def test_ledger(self):
        df = pd.read_csv("hedge_daily.csv")
        c = pd.read_csv("daily_C.csv")
        self.assertEqual(len(df), 7 * len(c))
        for name, book in df.groupby("method"):
            short = book[["short2", "short5", "short10"]].to_numpy()
            np.testing.assert_allclose(
                abs(np.diff(short, axis=0, prepend=np.zeros((1, 3)))).sum(axis=1),
                book.turnover,
                atol=5e-10,
            )
            if name == "Unhedged":
                np.testing.assert_allclose(book.net_return, c.net_return, atol=1e-10)
