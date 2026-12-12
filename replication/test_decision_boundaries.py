import unittest
from decision_boundaries import audit, factorial, holding
from risk_limits import candidates


class BoundaryTests(unittest.TestCase):
    def test_shared_optimum(self):
        pool=[p for p in candidates() if p["capital"]<=160]
        self.assertEqual(audit(pool,"greeks",290)["optimal_books"],"1/1/2")
        self.assertEqual(set(audit(pool,"full",290)["optimal_books"].split(";")),{"1/1/2","0/0/3"})

    def test_all_factorial_optima(self):
        rows=list(factorial())
        self.assertEqual(len(rows),72)
        for row in rows:
            feasible=[p for p in candidates(row["scale"])
                      if p[row["model"]+"_loss"]<=row["limit"]
                      and (not row["capital_cap"] or p["capital"]<=120)
                      and (not row["liquidity_cap"] or 12*p["calls"]+8*p["half_call_hedges"]+25*p["receivables"]<=40)]
            objective=max(p["profit"] for p in feasible)
            self.assertEqual(set(row["optimal_books"].split(";")),{holding(p) for p in feasible if p["profit"]==objective})
