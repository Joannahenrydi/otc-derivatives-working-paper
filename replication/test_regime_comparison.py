import unittest
from regime_comparison import matched_grid, regimes


class RegimeTests(unittest.TestCase):
    def test_regret_domain(self):
        rows=list(matched_grid())
        self.assertEqual(len(rows),153)
        for row in rows:
            self.assertEqual(row["feasible_regret"] is None,row["full_breach"]>0)
            if row["feasible_regret"] is not None:
                self.assertGreaterEqual(row["feasible_regret"],0)

    def test_nested_feasible_sets(self):
        rows=list(regimes())
        self.assertEqual(len(rows),27)
        for a,b,c in zip(rows[::3],rows[1::3],rows[2::3]):
            self.assertLessEqual(a["greeks_loss"],a["limit"])
            self.assertEqual(b["full_breach"],0)
            self.assertEqual(c["full_breach"],0)
            self.assertLessEqual(c["capital"],120)
            self.assertLessEqual(c["liquidity"],40)
            self.assertLessEqual(c["profit"],b["profit"])
