"""Cross shock, funding, budgets and execution costs on a common valuation base."""
import csv
import sys
from dataclasses import replace
from itertools import product
from attribution import explain
from real_data.experiments import observed_shocks
from real_data.pipeline import ROOT, market, save


def records(name):
    with (ROOT/name).open() as f:
        return list(csv.DictReader(f))


def run(panel, anchor=None):
    book,base,risks,asof,historical,_=observed_shocks(panel,anchor)
    stress=replace(base,spot=.9*base.spot,volatility=base.volatility+.05,rate=base.rate+.01,
                   credit_spread=base.credit_spread+.01,usd_per_foreign=base.usd_per_foreign*1.02/1.10)
    parts=[explain(lambda m:p.quantity*p.unit_usd(m),base,stress,r) for p,r in zip(book,risks)]
    synthetic=[[(a["approximation"],a["full"]) for a in parts]]
    quotes=records("quote-validation.csv")
    half=sum(int(q["held_out"])*float(q["mean_half_spread"]) for q in quotes)/sum(int(q["held_out"]) for q in quotes)
    allocations=records("institution-scale-allocation.csv")
    scenarios={}
    severity=[]
    for year in sorted({d[:4] for d,s in historical}):
        for hist in (0,1):
            shocks=[s for d,s in historical if d.startswith(year)] if hist else synthetic
            pool=[]
            for x,h,y in product(range(4),repeat=3):
                if h>x:
                    continue
                lots=(x,h,y)
                losses=[max(0,max(-sum(n*a[j] for n,a in zip(lots,s)) for s in shocks)) for j in (0,1)]
                pool.append((lots,40*x+20*h+50*y,12*x+8*h+25*y,*losses))
                severity.append(dict(year=year,historical=hist,lots=str(lots),observations=len(shocks),
                                     greeks_loss=losses[0],full_loss=losses[1]))
            scenarios[year,hist]=pool
    output=[]
    for r in allocations:
        for hist,fund,budget,execution in product((0,1),repeat=4):
            cap=float(r["capital_reference"]) if budget else 120
            liq=float(r["liquidity_reference"]) if budget else 40
            choices=[]
            for lots,k,l,g,f in scenarios[r["shock_year"],hist]:
                if r["capital_cap"]=="True" and k>cap or r["liquidity_cap"]=="True" and l>liq:
                    continue
                loss=g if r["model"]=="greeks" else f
                if loss>90:
                    continue
                x,h,y=lots
                profit=3*x-h+2*y-fund*l*float(r["funding_rate"])-execution*(x+.5*h)*half
                choices.append((profit,-k,-loss,lots,f))
            winner=max(choices,key=lambda p:p[:3])
            output.append(dict(entity=r["entity"],year=r["shock_year"],model=r["model"],
                               capital_cap=r["capital_cap"],liquidity_cap=r["liquidity_cap"],
                               historical=hist,funding=fund,budget=budget,execution=execution,
                               capital_reference=cap,liquidity_reference=liq,lots=str(winner[3]),
                               objective=winner[0],full_loss=winner[4],breach=max(0,winner[4]-90)))
    prefix="" if anchor is None else "original-base-"
    save(prefix+"controlled-cells.csv",output)
    save(prefix+"matched-severity.csv",severity)


if __name__=="__main__":
    from reproduce_risk import example_book, calibrated_example
    panel=market(*sys.argv[1:3])
    run(panel)
    book,base,_=example_book(calibrated_example())
    run(panel,(book,base))
