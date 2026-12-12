import unittest
from dataclasses import replace
from portfolio_risk import Market, Position, aggregate


class PortfolioTests(unittest.TestCase):
    def test_netting_boundaries_and_cancelled_risk(self):
        m=Market(100,.2,.03,.01,1)
        p=Position("A","B","set",1,lambda state:state.spot,frozenset(["spot"]),10,1)
        short=replace(p,quantity=-1)
        def run(other):
            return aggregate([p,other],m,{"A":30,"C":10})["A"]
        r=run(short)
        self.assertEqual((r["gross_positive_pv"],r["net_positive_pv"],r["headroom"]),(100,0,10))
        self.assertEqual(r["risk"]["delta"],0)
        self.assertIsNone(r["risk"]["cs01"])
        for field,value in (("entity","C"),("agreement",None),("counterparty","C")):
            self.assertEqual(run(replace(short,**{field:value}))["net_positive_pv"],100)
