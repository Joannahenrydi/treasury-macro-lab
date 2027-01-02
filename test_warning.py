import unittest
from warning import pd, signals, rebalance


class WarningTests(unittest.TestCase):
    def test_lags(self):
        i = pd.date_range("2020-01-01", periods=30)
        y = pd.DataFrame(dict(SVENY10=0.04, SVENY02=0.03), index=i)
        r = pd.DataFrame(dict(SOFR=0.04, TGCR=0.04), index=i)
        y.iloc[-2, 0] = 0.06
        r.iloc[-2, 0] = 0.05
        x = signals(y, r)
        self.assertFalse(x.vol.iloc[-2])
        self.assertTrue(x.vol.iloc[-1])
        self.assertFalse(x.funding_gap.iloc[-1])

    def test_collateral(self):
        debt, cash, draw = rebalance(100, 87, 0, 0.12, 5, 0.0001)
        self.assertEqual((debt, draw), (88, 1))
        self.assertAlmostEqual(cash, 0.9999)

    def test_draw_timing(self):
        p = pd.read_csv("warning_daily.csv")
        self.assertTrue((p[p.rollover].draw == 0).all())
        x = p[p.date == "2022-09-26"].set_index("rule")
        self.assertGreater(x.loc["vol", "opening"], 4.99)
        self.assertEqual(x.loc["slope", "opening"], 0)

    def test_baseline(self):
        a = pd.read_csv("warning.csv").query("rule=='never' and fee_bp==1")
        b = pd.read_csv("survival.csv").query("cash==0 and drag==50")
        self.assertEqual(list(a.pnl), list(b.pnl))
