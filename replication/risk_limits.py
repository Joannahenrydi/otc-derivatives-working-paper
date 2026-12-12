"""Historical error concentration and a matched, single-stress allocation experiment."""
import csv
import json
from dataclasses import asdict, replace
from itertools import product
from math import ceil
from statistics import correlation, mean
from model_validation import ROOT, write
from portfolio_risk import aggregate
from attribution import explain
from reproduce_risk import example_book, calibrated_example


def tail_summary(rows):
    errors = [abs(float(row["error"])) for row in rows]
    ordered = sorted(errors)
    result = dict(n=len(errors), mean=mean(errors), maximum=max(errors),
                  largest_share=max(errors)/sum(errors))
    for level in (95, 99):
        threshold = ordered[ceil(len(errors)*level/100)-1]
        tail = [x for x in errors if x >= threshold]
        result[f"p{level}"] = dict(threshold=threshold, count=len(tail), conditional_mean=mean(tail))
    for field in ("spot_return","vol_change"):
        moves = [abs(float(row[field])) for row in rows]
        result[field+"_abs_correlation"] = correlation(moves,errors)
        keep = [i for i,e in enumerate(errors) if e < max(errors)]
        result[field+"_excluding_max"] = correlation([moves[i] for i in keep],[errors[i] for i in keep])
    return result


def candidates(scale=1):
    book, base, stress = example_book(calibrated_example())
    if scale != 1:
        stress = replace(base, **{k: v + scale * (getattr(stress, k) - v) for k, v in asdict(base).items()})
    coefficients = []
    for i in range(len(book)):
        isolated = [replace(p,quantity=p.quantity if j == i else 0) for j,p in enumerate(book)]
        risk = aggregate(isolated,base,{"Demo":120})["Demo"]["risk"]
        p = book[i]
        explanation = explain(lambda m:p.quantity*p.unit_usd(m),base,stress,risk)
        coefficients.append((explanation["approximation"],explanation["full"]))
    for calls, hedges, receivables in product(range(4),range(4),range(4)):
        if hedges > calls:
            continue
        lots = (calls,hedges,receivables)
        cap = sum(n*p.economic_capital for n,p in zip(lots,book))
        profit = 3*calls + 2*receivables - hedges  # assumed annual USD 1 hedge cost per half-call
        losses = [max(0,-sum(n*c[j] for n,c in zip(lots,coefficients))) for j in range(2)]
        yield dict(calls=calls,half_call_hedges=hedges,receivables=receivables,capital=cap,
                   profit=profit,greeks_loss=losses[0],full_loss=losses[1])


def decisions():
    book = list(candidates())
    for cap,limit,model in product((80,120,160),range(50,301,5),("greeks","full")):
        feasible = [p for p in book if p["capital"]<=cap and p[model+"_loss"]<=limit]
        best = max(feasible,key=lambda p:(p["profit"],-p["capital"],-p[model+"_loss"]))
        yield dict(budget=cap,limit=limit,model=model,**best,full_breach=max(0,best["full_loss"]-limit))


if __name__ == "__main__":
    with (ROOT/"historical-replay.csv").open() as stream:
        summary=tail_summary(list(csv.DictReader(stream)))
    (ROOT/"error-tails.json").write_text(json.dumps(summary,indent=2)+"\n")
    write("allocation-model-comparison.csv",list(decisions()))
