"""Generate the committed precision and joint scenario audit."""
import csv
import json
from dataclasses import asdict, replace
from math import exp, log, sqrt
from pathlib import Path
from statistics import stdev
from attribution import explain
from portfolio_risk import Market, Position, scenario
from pricing import option_pv, spot_greeks
from research_result import calibrated_example


def example_book(example):
    spot = example["spot"]
    vol = example["historical_vol"]
    state = Market(spot, vol, .04, .012, 1.1)
    stressed = replace(state, spot=.9*spot, volatility=vol+.05, rate=.05,
                       credit_spread=.022, usd_per_foreign=1.02)
    def call(m):
        return option_pv(m.spot,spot,m.rate,.01,1,m.volatility,"call")
    # One-year zero-recovery foreign receivable with an assumed risky discount spread.
    def receivable(m):
        return 1000*m.usd_per_foreign*exp(-m.rate-m.credit_spread)
    option_factors = frozenset(("spot","volatility","rate"))
    book = [Position("Demo","A","illustrative-set",1,call,option_factors,40,3),
            Position("Demo","A","illustrative-set",-.5,call,option_factors,20,1),
            Position("Demo","B",None,1,receivable,frozenset(("rate","credit_spread","usd_per_foreign")),50,2)]
    return book, state, stressed


def audit():
    example = calibrated_example()
    book, state, stressed = example_book(example)
    call = book[0].unit_usd
    spot = state.spot
    with (Path(__file__).parent/"data/market_history_2025.csv").open() as f:
        closes = [float(r["SP500"]) for r in csv.DictReader(f) if r["SP500"]]
    returns = [log(b/a) for a,b in zip(closes,closes[1:])]
    base_result = scenario(book,state,state,{"Demo":120})
    attribution = explain(lambda m: sum(p.quantity*p.unit_usd(m) for p in book),
                          state, stressed, base_result["Demo"]["risk"])
    trade_pnl = [p.quantity*(p.unit_usd(stressed)-p.unit_usd(state)) for p in book]
    return dict(attribution=attribution, trade_pnl_usd=dict(zip(
                ("long_call","short_half_call","foreign_receivable"),trade_pnl)), example=example, precision=dict(arithmetic="binary64", display_vol_percent_decimals=2,
                display_usd_decimals=2), rounded_vol_prices=[call(replace(state,spot=s,volatility=.1868))
                for s in example["stress_spots"]], vol_windows={n:stdev(returns[-n:])*sqrt(252)
                for n in (21,63,126,len(returns))}, spot_bumps={h:spot_greeks(lambda s:call(replace(state,spot=s)),spot,h)
                for h in (.1,1,10)}, base=asdict(state), stress=asdict(stressed),
                base_result=base_result,
                joint_result=scenario(book,state,stressed,{"Demo":120}))


if __name__ == "__main__":
    print(json.dumps(audit(),indent=2,allow_nan=False))
