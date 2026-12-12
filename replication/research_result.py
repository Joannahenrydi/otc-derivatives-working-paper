"""Single-date research adapter for scalar market factors, in contract currency."""
import csv
from dataclasses import asdict, dataclass
import json
from math import log, sqrt
from pathlib import Path
from statistics import stdev
from pricing import option_pv, spot_greeks


@dataclass(frozen=True)
class Economics:
    fee_income: float
    hedge_cost: float
    credit_cost: float
    operating_cost: float
    funded_balance: float
    funding_spread: float
    allocated_capital: float
    hurdle: float


def research_result(revalue, factor, bump, stressed_factors, economics, years):
    """revalue returns signed position PV. Funding and hurdle are simple annual rates."""
    if years < 0 or not stressed_factors:
        raise ValueError("Require nonnegative horizon and at least one stress")
    delta, gamma = spot_greeks(revalue, factor, bump)
    funding = economics.funded_balance * economics.funding_spread * years
    capital_cost = economics.allocated_capital * economics.hurdle * years
    return dict(fair_value=revalue(factor), delta=delta, gamma=gamma,
                positive_stressed_pv=[max(revalue(s), 0) for s in stressed_factors],
                statutory_required_capital=None, funding_cost=funding,
                economic_profit=economics.fee_income - economics.hedge_cost -
                economics.credit_cost - economics.operating_cost - funding - capital_cost)


def calibrated_example():
    path = Path(__file__).parent / "data/market_history_2025.csv"
    with path.open() as file:
        closes = [(r["observation_date"], float(r["SP500"])) for r in csv.DictReader(file) if r["SP500"]]
    log_returns = [log(b / a) for (_, a), (_, b) in zip(closes, closes[1:])]
    vol = stdev(log_returns) * sqrt(252)
    date, spot = closes[-1]
    strike = spot
    def revalue(s):
        return option_pv(s, strike, .04, .01, 1, vol, "call")
    assumptions = Economics(12, 2, 1, 1, 50, .02, 40, .1)
    scenarios = [spot * k for k in (.9, 1, 1.1)]
    return dict(date=date, underlying="SP500", spot=spot, strike=strike,
                observed_returns=len(log_returns), historical_vol=vol,
                assumed_rate=.04, assumed_dividend_yield=.01, tenor_years=1,
                multiplier_usd_per_point=1, stress_spots=scenarios,
                assumed_economics_usd=asdict(assumptions),
                result=research_result(revalue, spot, 1, scenarios, assumptions, 1))


if __name__ == "__main__":
    print(json.dumps(calibrated_example(), indent=2))
