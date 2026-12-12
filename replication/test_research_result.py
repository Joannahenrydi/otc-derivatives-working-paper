import unittest
from research_result import Economics, research_result


class ResearchResultTests(unittest.TestCase):
    def test_signed_pv_exposure_floor_and_costs(self):
        costs = Economics(20, 3, 2, 1, 100, .02, 50, .1)
        result = research_result(lambda s: s-100, 95, 1, [90, 110], costs, 1)
        self.assertEqual(result, dict(fair_value=-5, delta=1, gamma=0,
                         positive_stressed_pv=[0, 10], statutory_required_capital=None,
                         funding_cost=2, economic_profit=7))
