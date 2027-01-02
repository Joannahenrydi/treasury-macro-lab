import unittest
from repo_analysis import np, pd, accrue, stress


class RepoTests(unittest.TestCase):
    def test_weekend(self):
        days = pd.to_datetime(["2023-01-06", "2023-01-09"])
        rates = pd.DataFrame({"r": [0.036, 0.09]}, index=days)
        self.assertAlmostEqual(accrue(rates, days).iloc[-1, 0], 0.0003)

    def test_haircut(self):
        self.assertAlmostEqual(stress(10, 20, 0, 0.05, 0.08)[2], 0.03)
        self.assertEqual(stress(10, 5, 100, 0.05, 0.08)[2], 0)
        loss, equity, call = stress(10, 10, 100, 0.05, 0.08)
        self.assertAlmostEqual(equity, loss * 10)
        self.assertAlmostEqual(0.9 - call, (1 - loss) * 0.92)

    def test_bridge(self):
        d = pd.read_csv("repo_results.csv")
        np.testing.assert_allclose(d.net_carry + d.price, d.excess, atol=2e-6)
        np.testing.assert_allclose(d.asset - d.SOFR, d.excess, atol=2e-6)
        x = (
            pd.read_csv("repo_leverage.csv")
            .query("repo_spread_bp==0")
            .merge(d, on=["period", "tenor"])
        )
        np.testing.assert_allclose(
            x.excess_over_cash_bp, x.leverage * x.excess, atol=0.00002
        )
