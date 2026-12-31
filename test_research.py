import unittest
from research import inputs, signals, np

class Checks(unittest.TestCase):
    def test_parallel(self):
        shock = 50 / 10000
        self.assertAlmostEqual(1e8*(-8*shock+75*shock**2/2), -3906250)

    def test_timing(self):
        y, _, s = inputs()
        a, h = signals(y, s)
        i = y.index.searchsorted("2022-01-03")
        y.iloc[i:] += .03
        s.iloc[i:] += 3
        b, g = signals(y, s)
        for x, z in [(a,b),(h,g)]:
            np.testing.assert_allclose(x.iloc[:i+2],z.iloc[:i+2])
            self.assertFalse(x.iloc[i+2:].equals(z.iloc[i+2:]))
