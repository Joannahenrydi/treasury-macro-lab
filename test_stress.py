import unittest
from stress import NAV, T, shocks, attribution, overlays
import numpy as np


class Stress(unittest.TestCase):
    def test_interpolation(self):
        np.testing.assert_allclose(shocks((25, 100)), [25, 53.125, 100])
        np.testing.assert_allclose(shocks((-100, -25)), [-100, -71.875, -25])

    def test_zero_coupon(self):
        risk = np.array([0.0, 2.0, 6.0])
        pnl, linear, convex = attribution(risk, 100.0)
        self.assertAlmostEqual(
            pnl.sum(), NAV * (0.4 * np.exp(-0.05) + 0.6 * np.exp(-0.1) - 1)
        )
        self.assertAlmostEqual(linear.sum(), -8e6)
        self.assertAlmostEqual(convex.sum(), 350000)
        np.testing.assert_allclose(attribution(risk, 0)[0], 0)

    def test_equal_risk(self):
        risk = np.array([[0, 2, 6], [1, 2, -1.0]])
        for name, h in overlays(risk):
            if name != "None":
                np.testing.assert_allclose(
                    (risk + h).sum(axis=1), 0.75 * risk.sum(axis=1)
                )
            if name == "Pro rata":
                np.testing.assert_allclose(h, -0.25 * risk)
