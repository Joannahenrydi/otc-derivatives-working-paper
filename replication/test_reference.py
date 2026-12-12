import csv
import random
import unittest
from math import exp, sqrt
from pathlib import Path
from statistics import mean, stdev
import pricing as p


class ReferenceTests(unittest.TestCase):
    def test_black_scholes_reference(self):
        value = lambda s: p.option_pv(s, 100, .05, 0, 1, .2, 'call')
        self.assertAlmostEqual(value(100), 10.45058357, places=7)
        delta, gamma = p.spot_greeks(value, 100, .01)
        self.assertAlmostEqual(delta, .63683065, places=6)
        self.assertAlmostEqual(gamma, .01876202, places=6)
        self.assertAlmostEqual(p.implied_volatility(value(100),100,100,.05,0,1,'call'), .2)

    def test_independent_terminal_simulation(self):
        rng = random.Random(17)
        payoffs = [exp(-.05)*max(100*exp(.03+.2*rng.gauss(0,1))-100,0) for _ in range(40000)]
        self.assertLess(abs(mean(payoffs)-10.45058357), 4*stdev(payoffs)/sqrt(len(payoffs)))

    def test_maturity_and_settlement(self):
        self.assertEqual(p.forward_pv(105,100,.05,.02,0),5)
        self.assertEqual(p.option_pv(95,100,.05,0,0,.2,'put'),5)
        self.assertEqual(p.variation_margin([100,102,99],2,10),[40,-60])

    def test_swap_par_and_curve_shift(self):
        schedule = [(0,.5,.5,.5),(.5,1,1,.5)]
        discount = lambda t: exp(-.03*t)
        par = 2*(exp(.04*.5)-1)
        def pv(rate):
            return sum(leg[2] for leg in p.swap_legs(schedule,schedule,discount,lambda t:exp(-rate*t),par,100))
        self.assertAlmostEqual(pv(.04),0)
        self.assertGreater(pv(.0401),0)

    def test_catalog_bindings(self):
        with Path(__file__).with_name('data').joinpath('products.csv').open() as f:
            rows=list(csv.DictReader(f))
        self.assertEqual(len({r['product_id'] for r in rows}),37)
        for row in rows:
            if row['implementation_status']=='limited_reference':
                for engine in row['pricing_engine'].split('|'):
                    self.assertTrue(callable(getattr(p,engine)))
