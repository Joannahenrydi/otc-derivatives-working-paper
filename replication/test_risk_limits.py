import unittest
from risk_limits import candidates, decisions, tail_summary


class RiskLimitTests(unittest.TestCase):
    def test_tail_convention(self):
        rows=[dict(error=-i,spot_return=i,vol_change=i) for i in range(1,101)]
        summary=tail_summary(rows)
        self.assertEqual(summary['p95'],dict(threshold=95,count=6,conditional_mean=97.5))

    def test_matched_limits(self):
        for row in decisions():
            self.assertLessEqual(row['capital'],row['budget'])
            self.assertLessEqual(row[row['model']+'_loss'],row['limit'])
        matched=next(p for p in candidates() if (p['calls'],p['half_call_hedges'],p['receivables'])==(1,1,1))
        self.assertAlmostEqual(matched['full_loss'],191.4830236555954)
        self.assertAlmostEqual(matched['greeks_loss'],182.43509230129968)
