"""Integer portfolios and LP relaxation diagnostics. Run with scipy installed."""
from itertools import product
from scipy.optimize import linprog
from allocation import Product

# HKD thousands per lot. Stress loss is additive under a common adverse scenario.
BOOK = [
    Product("FCN", 28, 5, 3, 2, 1, 60, 10, 3),
    Product("Equity TRS", 13, 2, 1, 1, 1, 20, 15, 5),
    Product("Equity option", 16, 4, 1, 1, 1, 25, 6, 3),
    Product("FX forward", 9, 1, 1, 1, 1, 10, 8, 4),
    Product("IRS", 14, 2, 2, 1, 1, 20, 9, 3),
    Product("CDS", 24, 3, 2, 4, 1, 40, 6, 2),
]
STRESS = (16, 6, 12, 3, 7, 18)


def analyse(book, stress, budgets):
    resources = [[p.capital for p in book], [p.liquidity for p in book], stress]
    profits = [p.economic_profit(.10) for p in book]
    portfolios = []
    for lots in product(*(range(p.limit + 1) for p in book)):
        usage = tuple(sum(n * a for n, a in zip(lots, row)) for row in resources)
        value = sum(n * a for n, a in zip(lots, profits))
        portfolios.append((value, lots, usage))
    portfolios.sort(reverse=True)

    def feasible(bounds):
        return (p for p in portfolios if all(u <= b for u, b in zip(p[2], bounds)))

    ranked = list(feasible(budgets))
    value, lots, usage = ranked[0]
    lp = linprog([-v for v in profits], A_ub=resources, b_ub=budgets,
                 bounds=[(0, p.limit) for p in book], method="highs")
    if not lp.success or -lp.fun + 1e-8 < value:
        raise RuntimeError("Relaxation failed validation")
    print(f"\nBudgets {budgets}; best lots {lots}; profit {value:g}; LP bound {-lp.fun:.3f}")
    print("Demand caps reached:", [p.name for p, n in zip(book, lots) if n == p.limit])
    for i, name in enumerate(("capital", "liquidity", "stress")):
        higher = list(budgets)
        higher[i] += 1
        gain = next(feasible(higher))[0] - value
        threshold = min((u[i] - budgets[i] for v, _, u in portfolios if v > value and
                         all(j == i or a <= b for j, (a, b) in enumerate(zip(u, budgets)))), default=None)
        slack = budgets[i] - usage[i]
        print(f"{name}: used {usage[i]}, slack {slack}, binding {slack == 0}, "
              f"LP dual {-lp.ineqlin.marginals[i]:.3f}, integer +1 gain {gain:g}, "
              f"first profitable budget increase {threshold}")
    print("Next feasible portfolios (profit, lots, usage):", ranked[1:4])
    return ranked[0]


if __name__ == "__main__":
    for size, risk_limit in [(2, 1000), (6, 40)]:
        print("Lot order:", [p.name for p in BOOK[:size]])
        for capital in (160, 100, 60):
            analyse(BOOK[:size], STRESS[:size], (capital, 60, risk_limit))
    print("Stress budget sensitivity at capital 100")
    for risk_limit in (25, 60):
        analyse(BOOK, STRESS, (100, 60, risk_limit))
