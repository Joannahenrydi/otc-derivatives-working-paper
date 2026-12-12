import unittest
from allocation import Product, optimize


class AllocationTests(unittest.TestCase):
    def test_budget_and_demand(self):
        p = Product('test', 10, 1, 1, 1, 1, 5, 3, 4)
        for capital, liquidity, expected in [(0, 50, 0), (10, 50, 2), (50, 3, 1), (50, 50, 4)]:
            self.assertEqual(optimize([p], capital, liquidity, .2), ((expected,), 5 * expected))
        self.assertEqual(optimize([p], 50, 50, 2), ((0,), 0))
