"""Fixed-book stress ladder, grouped path audit and historical shock replay."""
import csv
from dataclasses import asdict, replace
from itertools import permutations
from math import log, sqrt
from pathlib import Path
from statistics import stdev
from attribution import explain
from portfolio_risk import aggregate
from reproduce_risk import example_book, calibrated_example

ROOT = Path(__file__).parent


def path_contributions(value, base, stress, groups):
    """Direct permutation benchmark, independent of subset-weighted implementation."""
    rows = []
    for order in permutations(groups):
        state = base
        previous = value(state)
        row = {"order": " > ".join(order)}
        for group in order:
            state = replace(state, **{key: getattr(stress,key) for key in groups[group]})
            current = value(state)
            row[group] = current - previous
            previous = current
        rows.append(row)
    return rows


def historical_moves():
    with (ROOT/"data/market_history_2025.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    returns = []
    last_close = None
    previous = None
    for row in rows:
        if not row["SP500"]:
            continue
        close = float(row["SP500"])
        if last_close is not None:
            returns.append(log(close/last_close))
        last_close = close
        required = ("DGS10","BAMLH0A0HYM2","DEXHKUS")
        if len(returns) < 21 or not all(row[k] for k in required):
            previous = None
            continue
        current = (row["observation_date"], close, stdev(returns[-21:])*sqrt(252),
                   *(float(row[k]) for k in required))
        if previous:
            yield dict(start=previous[0], end=current[0], spot_return=close/previous[1]-1,
                       vol_change=current[2]-previous[2], rate_change=(current[3]-previous[3])/100,
                       spread_change=(current[4]-previous[4])/100, fx_return=previous[5]/current[5]-1)
        previous = current


def write(name, rows):
    with (ROOT/name).open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=rows[0],lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def run():
    book, base, stress = example_book(calibrated_example())
    risk = aggregate(book,base,{"Demo":120})["Demo"]["risk"]
    def value(state):
        return sum(p.quantity*p.unit_usd(state) for p in book)
    def results(state):
        a = explain(value,base,state,risk)
        return dict(full=a["full"],greeks=a["approximation"],error=a["approximation_residual"],
                    standalone=sum(r["standalone"] for r in a["factors"].values()),
                    interaction=a["interaction"], **{f:r["shapley"] for f,r in a["factors"].items()})
    ladder=[]
    for scale in (.1,.5,1,2):
        state=replace(base,**{k:v+scale*(getattr(stress,k)-v) for k,v in asdict(base).items()})
        ladder.append(dict(spot_shock_pct=-10*scale,**results(state)))
    write("stress-ladder.csv",ladder)
    grouped=path_contributions(value,base,stress,{"equity":("spot","volatility"),"rates_credit":("rate","credit_spread"),"fx":("usd_per_foreign",)})
    write("grouped-paths.csv",grouped)
    replay=[]
    for m in historical_moves():
        state=replace(base,spot=base.spot*(1+m["spot_return"]),volatility=base.volatility+m["vol_change"],
                      rate=base.rate+m["rate_change"],credit_spread=base.credit_spread+m["spread_change"],
                      usd_per_foreign=base.usd_per_foreign*(1+m["fx_return"]))
        replay.append(dict(**m,**results(state)))
    write("historical-replay.csv",replay)


if __name__ == "__main__":
    run()
