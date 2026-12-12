import unittest
from substitution import experiment


class SubstitutionTests(unittest.TestCase):
    def test_grid_and_monotonicity(self):
        overlap, rows, thresholds = experiment()
        self.assertEqual((len(overlap),len(rows),len(thresholds)),(153,9486,306))
        self.assertTrue(all(r["profit_gain"] is None or r["profit_gain"]>=0 for r in rows))
        self.assertTrue(all(r["liquidity"]<=r["liquidity_budget"] for r in rows))
        self.assertEqual([sum(r["jaccard"]==x for r in overlap) for x in (0,.5,1)],[30,1,122])
        case=[r for r in rows if (r["capital_budget"],r["stress_limit"],r["model"])==(120,270,"full")]
        self.assertEqual([r["selected"] for r in case],["2/2/0"]*5+["1/1/1"]*5+["0/0/2"]*21)
        self.assertEqual({r["profit"] for r in case},{4})
