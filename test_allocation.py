import unittest
import pandas as pd
import numpy as np
from allocation import W, POLICIES


class PortfolioChecks(unittest.TestCase):
    def test_grid(self):
        self.assertEqual(len(W), 57)
        np.testing.assert_allclose(W.sum(axis=1), 1)
        self.assertTrue((W >= 0).all() and W.max() <= 0.8)

    def test_constraints(self):
        d = pd.read_csv("allocation_monthly.csv")
        self.assertEqual(len(d), 252 * len(POLICIES))
        self.assertTrue((d.information_date < d.date).all())
        self.assertLessEqual(
            d[d.policy.isin(["Asset capped", "Constrained"])].capital.max(),
            0.04 + 1e-12,
        )
        np.testing.assert_allclose(
            d.short5 * 5, 0.25 * (2 * d.w2 + 5 * d.w5 + 10 * d.w10)
        )
        np.testing.assert_allclose(
            d.net, d.loc[:, "asset":"trading"].sum(axis=1), atol=1e-12
        )

    def test_baseline(self):
        d = pd.read_csv("allocation_monthly.csv")
        g = d[(d.policy == "Constrained") & (d.date >= "2022")]
        s = pd.read_csv("allocation_results.csv").query(
            "period=='test' and policy=='Constrained'"
        )
        self.assertAlmostEqual(10000 * g.net.sum() / g.years.sum(), s.net.iloc[0], 5)
