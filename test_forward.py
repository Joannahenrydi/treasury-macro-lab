import unittest
from forward import np, pd, components, ridge, T


class ForwardTests(unittest.TestCase):
    def test_flat(self):
        terms = components(np.full(4, 0.04), np.zeros(3), np.zeros(3))
        np.testing.assert_allclose(terms.sum(axis=0), np.expm1(0.04 / 12))

    def test_ridge_constant(self):
        np.testing.assert_allclose(
            ridge(np.ones((50, 3)), np.ones((50, 3)), np.ones(3)), 0
        )

    def test_dates(self):
        f = pd.read_csv("forward_nodes.csv")
        d = pd.read_csv("forward_monthly.csv")
        self.assertEqual(len(f), 252 * 9)
        m = f.merge(d, on=["date", "rule"], validate="many_to_one")
        self.assertTrue(((m.last_label <= m.cutoff) & (m.cutoff < m.date)).all())
        self.assertTrue(np.isfinite(m.forecast_bp).all())

    def test_decisions(self):
        d = pd.read_csv("forward_monthly.csv")
        a = pd.read_csv("forward_decisions.csv")
        np.testing.assert_array_equal(d.deployed > 0, a.reason == "invested")
        self.assertTrue(
            (a.loc[a.reason == "negative economics", "max_economic_bp"] <= 0).all()
        )
