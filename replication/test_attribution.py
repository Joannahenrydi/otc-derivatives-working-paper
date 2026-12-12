import unittest
from dataclasses import replace
from attribution import explain
from portfolio_risk import Market
from reproduce_risk import audit


class ExplainTests(unittest.TestCase):
    def test_bilinear_interaction(self):
        base=Market(1,.2,.01,0,1)
        risk=dict(delta=1,gamma=0,fx_delta=1,vega=0,dv01=0,cs01=0)
        result=explain(lambda m:m.spot*m.usd_per_foreign,base,
                       replace(base,spot=3,usd_per_foreign=4),risk)
        self.assertAlmostEqual(result["interaction"],6)
        self.assertAlmostEqual(result["factors"]["spot"]["shapley"],5)
        self.assertAlmostEqual(result["factors"]["usd_per_foreign"]["shapley"],6)

    def test_trade_factor_and_portfolio_reconcile(self):
        data=audit()
        pnl=data["joint_result"]["Demo"]["pnl"]
        self.assertAlmostEqual(data["attribution"]["full"],pnl)
        self.assertAlmostEqual(sum(data["trade_pnl_usd"].values()),pnl)
        self.assertAlmostEqual(data["attribution"]["reconciliation"],0)
