import unittest
from liquidity import settle
from stress_mc import np, liquidate, simulate, es


class StressTests(unittest.TestCase):
    def test_waterfall(self):
        for v, d, c, h, w in [
            (90, 80, 10, 0.15, 0.2),
            (75, 80, 10, 0.15, 0.05),
            (100, 70, 0, 0.05, 0),
        ]:
            a, b, e, _, call, paid, sale, _ = settle(v, d, c, h, 1 - w, 0.005)
            got = liquidate(
                np.array([float(v)]),
                np.array([d]),
                np.array([c]),
                h,
                np.array([w]),
                0.005,
            )
            np.testing.assert_allclose(
                np.ravel(got), [a, b, e, sale, call - paid], atol=1e-7
            )

    def test_boundary(self):
        for b in [0, 10, 20]:
            for shift in [-0.01, 0.01]:
                v = np.array([70 / 0.85 + shift])
                x = liquidate(
                    v,
                    np.array([70 + b]),
                    np.array([b]),
                    0.15,
                    np.array([b / (70 + b)]),
                    0.005,
                )
                self.assertEqual(x[3][0] > 0, shift < 0)

    def test_margin_only(self):
        x = np.full((3, 20, 2), 0.001)
        s = [simulate(x, np.zeros((3, 20)), b, 0, 0.15, 0.005)[0] for b in (0, 20)]
        np.testing.assert_allclose(*s)
        self.assertGreater(s[0][0], 0)

    def test_es(self):
        self.assertEqual(es(np.arange(40)), 38.5)
