"""Decision disagreement in the matched grid and in three synthetic regimes."""
from itertools import product
from model_validation import write
from risk_limits import candidates


def best(books, model, limit):
    loss = model + "_loss"
    return max((p for p in books if p[loss] <= limit),
               key=lambda p: (p["profit"], -p["capital"], -p[loss]))


def liquidity(p):
    return 12*p["calls"] + 8*p["half_call_hedges"] + 25*p["receivables"]


def matched_grid():
    books = list(candidates())
    for cap, limit in product((80,120,160),range(50,301,5)):
        pool = [p for p in books if p["capital"] <= cap]
        a, b = (best(pool, m, limit) for m in ("greeks","full"))
        breach = max(0, a["full_loss"]-limit)
        yield dict(capital_budget=cap, limit=limit, candidates=len(pool),
                   greeks_only=sum(p["greeks_loss"]<=limit<p["full_loss"] for p in pool),
                   full_only=sum(p["full_loss"]<=limit<p["greeks_loss"] for p in pool),
                   different_book=a!=b, full_breach=breach,
                   feasible_regret=None if breach else b["profit"]-a["profit"])


def regimes():
    for scale in (.5,1,2):
        books=list(candidates(scale))
        for limit, regime in product((90,180,270), "ABC"):
            pool=books
            if regime=="C":
                pool=[p for p in pool if p["capital"]<=120 and liquidity(p)<=40]
            p=best(pool,"greeks" if regime=="A" else "full",limit)
            yield dict(scale=scale,limit=limit,regime=regime,**p,liquidity=liquidity(p),
                       capital_fraction_of_120=p["capital"]/120,
                       liquidity_fraction_of_40=liquidity(p)/40,
                       full_breach=max(0,p["full_loss"]-limit))


if __name__=="__main__":
    write("matched-disagreement.csv",list(matched_grid()))
    write("three-regimes.csv",list(regimes()))
