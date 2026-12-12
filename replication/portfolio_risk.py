"""Same-date joint repricing, in USD. Market fields are absolute levels."""
from collections import defaultdict
from dataclasses import dataclass, replace
from typing import Callable


@dataclass(frozen=True)
class Market:
    spot: float
    volatility: float
    rate: float
    credit_spread: float
    usd_per_foreign: float


@dataclass(frozen=True)
class Position:
    entity: str
    counterparty: str
    # Supply a set only after verifying enforceability. None means standalone.
    agreement: str | None
    quantity: float
    unit_usd: Callable[[Market], float]
    factors: frozenset
    economic_capital: float  # unsigned total allocation to this position
    annual_profit: float  # signed position total after economic capital charge


BUMPS = {"spot": 1., "volatility": .01, "rate": .0001, "credit_spread": .0001,
         "usd_per_foreign": .0001}


def aggregate(positions, market, capital_budgets):
    groups = defaultdict(list)
    for position in positions:
        groups[position.entity].append(position)
    result = {}
    for entity, book in groups.items():
        def value(state):
            return sum(p.quantity * p.unit_usd(state) for p in book)
        base = value(market)
        risks = {}
        for factor, name in zip(BUMPS, ("delta", "vega", "dv01", "cs01", "fx_delta")):
            if not any(factor in p.factors for p in book):
                risks[name] = None
                continue
            level = getattr(market, factor)
            h = BUMPS[factor]
            up = value(replace(market, **{factor: level+h}))
            down = value(replace(market, **{factor: level-h}))
            risks[name] = (up-down)/2
            if factor in ("spot", "usd_per_foreign"):
                risks[name] /= h
            if factor == "spot":
                risks["gamma"] = (up-2*base+down)/h**2
        risks.setdefault("gamma", None)
        sets = defaultdict(float)
        gross = 0.
        for i, p in enumerate(book):
            pv = p.quantity * p.unit_usd(market)
            key = (p.counterparty, p.agreement, i if p.agreement is None else None)
            sets[key] += pv
            gross += max(pv, 0)
        capital = sum(p.economic_capital for p in book)
        result[entity] = dict(pv=base, risk=risks, gross_positive_pv=gross,
                              net_positive_pv=sum(max(v, 0) for v in sets.values()),
                              annual_profit=sum(p.annual_profit for p in book),
                              economic_capital=capital, headroom=capital_budgets[entity]-capital,
                              statutory_capital=None)
    return result


def scenario(positions, base, stressed, budgets):
    before = aggregate(positions, base, budgets)
    after = aggregate(positions, stressed, budgets)
    for entity, record in after.items():
        record["pnl"] = record["pv"] - before[entity]["pv"]
    return after
