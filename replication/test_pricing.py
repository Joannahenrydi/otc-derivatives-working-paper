import unittest
from pricing import forward_pv, futures_quote, option_pv, swap_pv


class ContractTests(unittest.TestCase):
    def test_parity(self):
        terms = (100, 105, .04, .01, 2)
        for vol in (0, .25):
            difference = option_pv(*terms, vol, 'call') - option_pv(*terms, vol, 'put')
            self.assertAlmostEqual(difference, forward_pv(*terms))

    def test_at_market_forward(self):
        quote = futures_quote(100, .04, .01, 2)
        self.assertAlmostEqual(forward_pv(100, quote, .04, .01, 2), 0)

    def test_swap(self):
        self.assertAlmostEqual(swap_pv([(.5, .05, .98), (.5, .04, .96)], .04, 1000), 4.9)
