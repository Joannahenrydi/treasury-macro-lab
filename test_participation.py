import unittest
from participation import BOOK, CAP, USED, pick, np, pd


class Participation(unittest.TestCase):
    def test_bounds(self):
        self.assertLessEqual(CAP.max(), 0.04000001)
        self.assertEqual(CAP[0], 0)
        np.testing.assert_allclose(USED * 4, np.round(USED * 4))

    def test_switch(self):
        s = np.zeros(len(BOOK))
        s[-1] = 0.0001
        self.assertEqual(pick(s, 0, 0, 0), len(s) - 1)
        self.assertEqual(pick(s, 0, 0, 1), 0)
        self.assertEqual(pick(s, 0, 25, 0), 0)

    def test_idle(self):
        d = pd.read_csv("participation_monthly.csv")
        self.assertTrue((d.cutoff < d.date).all())
        idle = d[d.used == 0]
        np.testing.assert_allclose(idle.net, -0.0001 * idle.turnover)
        self.assertEqual(len(d), 252 * 5)
