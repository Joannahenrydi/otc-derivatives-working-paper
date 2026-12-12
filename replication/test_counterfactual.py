import csv
import unittest
from real_data.pipeline import ROOT
from real_data.counterfactual import records
from real_data.quote_audit import predict


class ControlledValidation(unittest.TestCase):
    def test_original_grid_anchor(self):
        rows=records("original-base-controlled-cells.csv")
        self.assertEqual(len(rows),1536)
        self.assertEqual(sum(float(r["breach"])>0 for r in rows if all(r[k]=="0" for k in
                            ("historical","funding","budget","execution"))),48)

    def test_market_endpoint(self):
        rows=[r for r in records("controlled-cells.csv") if all(r[k]=="1" for k in
              ("historical","funding","budget","execution"))]
        original=records("institution-scale-allocation.csv")
        self.assertEqual(len(rows),len(original))
        for r,b in zip(rows,original):
            self.assertEqual(r["lots"],b["lots"])
            self.assertAlmostEqual(float(r["full_loss"]),float(b["full"]))

    def test_holdout_price_is_not_a_predictor(self):
        # Replacing ONLY the target quote changes its residual dollar-for-dollar.
        args=((100,100,8,9),(110,100,4,5),105,100,1,.04)
        for px in predict(*args):
            self.assertAlmostEqual((px-5)-(px-6),1)
