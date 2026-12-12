"""Discrete liquidity relaxation and overlap of profit-maximizing sets."""
from itertools import product
from decision_boundaries import audit
from regime_comparison import liquidity
from risk_limits import candidates
from model_validation import write


def overlap(a, b):
    left = set(a["optimal_books"].split(";"))
    right = set(b["optimal_books"].split(";"))
    shared = len(left & right)
    return dict(greeks_count=len(left), full_count=len(right), shared=shared,
                union=len(left | right), jaccard=shared / len(left | right))


def experiment():
    books = list(candidates())
    matched, steps, thresholds = [], [], []
    for cap, limit in product((80,120,160),range(50,301,5)):
        pool = [p for p in books if p["capital"] <= cap]
        matched.append(dict(capital_budget=cap, stress_limit=limit,
                            **overlap(audit(pool,"greeks",limit),audit(pool,"full",limit))))
        for model in ("greeks","full"):
            previous = None
            first = dict(set_change=None, selection_change=None, profit_increase=None)
            for budget in range(40,71):
                result = audit([p for p in pool if liquidity(p)<=budget],model,limit)
                if previous:
                    for event, field in (("set_change","optimal_books"),("selection_change","selected"),
                                         ("profit_increase","profit")):
                        if first[event] is None and result[field] != previous[field]:
                            first[event] = budget
                steps.append(dict(capital_budget=cap,stress_limit=limit,model=model,
                                  liquidity_budget=budget,profit_gain=None if previous is None else
                                  result["profit"]-previous["profit"],**result))
                previous = result
            thresholds.append(dict(capital_budget=cap,stress_limit=limit,model=model,**first))
    return matched, steps, thresholds


if __name__ == "__main__":
    for name, rows in zip(("optimal-overlap.csv","liquidity-steps.csv","liquidity-thresholds.csv"),experiment()):
        write(name,rows)
