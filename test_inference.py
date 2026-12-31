import unittest
import numpy as np
from inference import hac, sample, simulate


class Validation(unittest.TestCase):
    def test_circular(self):
        ix = sample(17, 5, 25, np.random.default_rng(7))
        self.assertEqual(ix.shape, (25, 17))
        for start in range(0, 17, 5):
            self.assertTrue(np.all(np.diff(ix[:, start : start + 5], axis=1) % 17 == 1))

    def test_static(self):
        rng = np.random.default_rng(3)
        prices = rng.normal(size=(100, 3)) * 0.01
        w = np.tile([0.2, 0.3, 0.5], (100, 1))
        fees = np.full(100, 0.0001)
        draws = simulate(prices @ w[0] - fees, w, prices, fees, 21, 213)
        np.testing.assert_allclose(draws, 0, atol=1e-13)

    def test_hac_dense(self):
        rng = np.random.default_rng(4)
        x = rng.normal(size=(50, 3))
        y = x.sum(axis=1) + rng.normal(size=50)
        beta, se, _ = hac(y, x, 5)
        design = np.column_stack([np.ones(50), x])
        inv = np.linalg.pinv(design)
        residual = y - design @ (inv @ y)
        time = np.arange(50)
        kernel = np.maximum(1 - abs(time[:, None] - time) / 6, 0)
        cov = (inv * residual) @ kernel @ (inv * residual).T * 50 / 46
        np.testing.assert_allclose(beta, inv @ y)
        np.testing.assert_allclose(se**2, cov.diagonal())
