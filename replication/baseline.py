"""Reproduce observed entity returns and the illustrative ex-ante sensitivity grid."""
import csv
from itertools import product
from pathlib import Path


def returns(previous, current):
    def average_balance(field):
        return (float(previous[field]) + float(current[field])) / 2

    profit = float(current["net_profit"])
    return profit / average_balance("equity"), profit / average_balance("assets")


def counterfactual(revenue_change, recurring_cost, equity_injection):
    # Illustrative USD millions. Revenue = 100, pretax margin = 20%, equity = 100.
    profit = 100 * (1 + revenue_change) * 0.20 - recurring_cost
    return profit, profit / (100 + equity_injection)


if __name__ == "__main__":
    with Path(__file__).with_name("data").joinpath("firm_financials.csv").open() as stream:
        panel = {}
        for row in csv.DictReader(stream):
            key = (row["entity"], int(row["year"]))
            if key in panel:
                raise ValueError(f"Duplicate entity-year: {key}")
            panel[key] = row
    for (entity, year), current in sorted(panel.items()):
        previous = panel.get((entity, year - 1))
        if previous is None:
            continue
        if previous["unit"] != current["unit"]:
            raise ValueError(f"Inconsistent units for {entity} in {year}")
        roe, roa = returns(previous, current)
        print(f"{entity} {year}: ROE {roe:.2%}, ROA {roa:.2%}")
    print("Hypothetical pretax scenarios in USD millions")
    print("revenue_change,cost,equity_added,profit,roe")
    for change, cost, equity in product((0, -0.10, -0.20), (0, 5), (0, 30)):
        profit, ratio = counterfactual(change, cost, equity)
        print(f"{change:.0%},{cost},{equity},{profit:.2f},{ratio:.2%}")
