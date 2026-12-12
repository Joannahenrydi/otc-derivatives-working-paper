import unittest
from statistics import mean
from attribution import explain
from model_validation import path_contributions
from portfolio_risk import Market, BUMPS


class AttributionAxioms(unittest.TestCase):
    def test_dummy_symmetry_additivity_and_path_benchmark(self):
        a=Market(1,1,1,1,1)
        b=Market(2,2,2,2,2)
        risks=dict(delta=0,gamma=0,vega=0,dv01=0,cs01=0,fx_delta=0)
        f=lambda m:m.spot*m.volatility*m.rate
        g=lambda m:m.spot*m.usd_per_foreign
        def shares(fn):
            return {k:r["shapley"] for k,r in explain(fn,a,b,risks)["factors"].items()}
        x,y,z=shares(f),shares(g),shares(lambda m:f(m)+g(m))
        self.assertEqual(x["credit_spread"],0)
        self.assertAlmostEqual(x["spot"],x["volatility"])
        paths=path_contributions(f,a,b,{k:(k,) for k in BUMPS})
        for k in BUMPS:
            self.assertAlmostEqual(x[k]+y[k],z[k])
            self.assertAlmostEqual(x[k],mean(row[k] for row in paths))
