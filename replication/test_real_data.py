import csv
import unittest
from real_data.contracts import value
from real_data.pipeline import ROOT


class PublicDataControls(unittest.TestCase):
    def rows(self,name):
        with (ROOT/name).open() as f:
            return list(csv.DictReader(f))

    def test_held_out_quotes(self):
        rows=self.rows("quote-validation.csv")
        self.assertEqual(sum(int(r["held_out"]) for r in rows),694)
        self.assertTrue(all(int(r["inside_count"])<=int(r["held_out"]) for r in rows))

    def test_replay_reconciles(self):
        rows=self.rows("observed-shock-replay.csv")
        for r in rows:
            self.assertLess(r["start"],r["end"])
            self.assertLessEqual(r["end"],r["asof"])
            self.assertAlmostEqual(float(r["full"]),sum(float(r[k]) for k in
                ("spot","volatility","rate","credit_spread","usd_per_foreign")))

    def test_feasible_sets(self):
        rows=self.rows("institution-scale-allocation.csv")
        self.assertEqual(len(rows),96)
        for r in rows:
            self.assertIn(r["lots"],r["feasible_books"].split(";"))
            self.assertIn(r["lots"],r["optimal_books"].split(";"))
            self.assertLessEqual(float(r[r["model"]]),90)
            self.assertEqual(r["statutory_capital"],"")

    def test_note_deterministic_limit(self):
        m=dict(spot=100,vol=0,rate=0)
        t=dict(initial_spot=100,dividend=0)
        self.assertEqual(value("FCN",m,t,4)["pv_usd"],1080)
        self.assertEqual(value("Snowball",m,t,4)["pv_usd"],1020)
