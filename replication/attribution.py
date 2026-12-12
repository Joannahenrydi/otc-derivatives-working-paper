"""Same-date attribution of signed USD PV changes within one legal entity."""
from dataclasses import replace
from itertools import combinations
from math import comb
from portfolio_risk import BUMPS


def explain(value, base, stress, risk):
    factors = tuple(BUMPS)
    states = {}
    for size in range(len(factors)+1):
        for subset in combinations(factors, size):
            changes = {f: getattr(stress, f) for f in subset}
            states[frozenset(subset)] = value(replace(base, **changes))
    initial = states[frozenset()]
    full = states[frozenset(factors)] - initial
    rows = {}
    shift = lambda f: getattr(stress, f) - getattr(base, f)
    # An unsupported sensitivity leaves the approximation unavailable.
    metrics = ("delta", "vega", "dv01", "cs01", "fx_delta")
    gamma = risk["gamma"]
    gamma_term = None if gamma is None else .5 * gamma * shift("spot")**2
    for f, metric in zip(factors, metrics):
        unit = 1 if metric in ("delta","fx_delta") else BUMPS[f]
        sensitivity = risk[metric]
        approx = None if sensitivity is None else sensitivity * shift(f) / unit
        if f == "spot":
            approx = None if approx is None or gamma_term is None else approx + gamma_term
        marginal = [(states[s | {f}] - pv, len(s)) for s,pv in states.items() if f not in s]
        shapley = sum(move / (len(factors)*comb(len(factors)-1,k)) for move,k in marginal)
        rows[f] = dict(greeks=approx, standalone=states[frozenset([f])]-initial,
                       shapley=shapley, marginal_min=min(v for v,_ in marginal),
                       marginal_max=max(v for v,_ in marginal))
    terms = [row["greeks"] for row in rows.values()]
    total = None if None in terms else sum(terms)
    return dict(full=full, factors=rows, spot_gamma_term=gamma_term, approximation=total,
                approximation_residual=None if total is None else full-total,
                interaction=full-sum(r["standalone"] for r in rows.values()),
                reconciliation=full-sum(r["shapley"] for r in rows.values()))
