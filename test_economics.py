import unittest
from economics import bridge, T, np, pd


class Economics(unittest.TestCase):
    def test_flat_unhedged(self):
        d = bridge(T * 100, 150, [10] * 3, 0, 0, 50)
        np.testing.assert_allclose(d["economic"], T * 100 - 160)

    def test_identity(self):
        d = pd.read_csv("economics.csv")
        np.testing.assert_allclose(d.short_fraction * 5, 0.25 * d.tenor)
        np.testing.assert_allclose(
            d.asset - d.funding + d.hedge_pnl - d.hedge_cost - d.capital_cost,
            d.economic,
            atol=0.000004,
        )
        self.assertEqual(len(d), 72)
        g = pd.read_csv("economics_grid.csv")
        self.assertTrue((g.groupby("period").size() == 54).all())
