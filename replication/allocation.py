"""Exact enumeration of a small, illustrative one-year integer allocation problem."""
from dataclasses import dataclass
from itertools import product


@dataclass(frozen=True)
class Product:
    name: str
    revenue: int
    hedge: int
    funding: int
    credit: int
    operating: int
    capital: int
    liquidity: int
    limit: int

    def economic_profit(self, hurdle):
        return self.revenue - self.hedge - self.funding - self.credit - self.operating - hurdle * self.capital


def optimize(products, capital_budget, liquidity_budget, hurdle):
    if min(capital_budget, liquidity_budget, hurdle) < 0:
        raise ValueError("Budgets and hurdle must be nonnegative")
    best_profit = 0
    best_units = (0,) * len(products)
    for units in product(*(range(p.limit + 1) for p in products)):
        capital = sum(n * p.capital for n, p in zip(units, products))
        liquidity = sum(n * p.liquidity for n, p in zip(units, products))
        if capital <= capital_budget and liquidity <= liquidity_budget:
            profit = sum(n * p.economic_profit(hurdle) for n, p in zip(units, products))
            if profit > best_profit:
                best_profit, best_units = profit, units
    return best_units, best_profit


if __name__ == "__main__":
    # Illustrative inputs per lot in HKD thousands. One period, linear costs.
    products = [Product("FCN", 28, 5, 3, 2, 1, 60, 10, 3),
                Product("Equity TRS", 13, 2, 1, 1, 1, 20, 15, 5)]
    for budget in (160, 100, 60):
        units, profit = optimize(products, budget, 60, .10)
        print(f"Capital {budget}, FCN {units[0]}, TRS {units[1]}, economic profit {profit:g}")
