"""Replay observed shocks on a fixed synthetic broker and enumerate constrained books."""
import csv
import sys
from dataclasses import replace
from itertools import product
from statistics import mean
from attribution import explain
from portfolio_risk import aggregate, Market
from reproduce_risk import example_book
from real_data.pipeline import ROOT, market, save


def observed_shocks(panel, anchor=None):
    fields=("SP500","VIXCLS","DGS10","BAMLH0A0HYM2","DEXHKUS","SOFR")
    complete=[d for d,r in panel.items() if all(f in r for f in fields)]
    asof=complete[-1]
    m=panel[asof]
    book,_,_=example_book({"spot":m["SP500"],"historical_vol":m["VIXCLS"]/100})
    base=Market(m["SP500"],m["VIXCLS"]/100,m["DGS10"]/100,m["BAMLH0A0HYM2"]/100,1/m["DEXHKUS"])
    # The synthetic foreign receivable is now denominated in HKD.
    if anchor is not None:
        book,base=anchor
    unit_risks=[]
    for i in range(3):
        isolated=[replace(p,quantity=p.quantity if j==i else 0) for j,p in enumerate(book)]
        unit_risks.append(aggregate(isolated,base,{"Demo":120})["Demo"]["risk"])
    previous=None
    replay=[]
    unit_shocks=[]
    for d,r in panel.items():
        if "SP500" not in r:
            continue
        if not all(f in r for f in fields):
            previous=None
            continue
        if previous:
            day,p=previous
            state=Market(base.spot*r["SP500"]/p["SP500"],base.volatility*r["VIXCLS"]/p["VIXCLS"],
                         base.rate+(r["DGS10"]-p["DGS10"])/100,
                         base.credit_spread+(r["BAMLH0A0HYM2"]-p["BAMLH0A0HYM2"])/100,
                         base.usd_per_foreign*p["DEXHKUS"]/r["DEXHKUS"])
            # A relative VIX shock preserves positivity at a different base volatility.
            parts=[explain(lambda x:pos.quantity*pos.unit_usd(x),base,state,risk)
                   for pos,risk in zip(book,unit_risks)]
            replay.append(dict(start=day,end=d,asof=asof,full=sum(a["full"] for a in parts),
                               greeks=sum(a["approximation"] for a in parts),
                               **{f:sum(a["factors"][f]["shapley"] for a in parts) for f in vars(base)}))
            unit_shocks.append((d,[(a["approximation"],a["full"]) for a in parts]))
        previous=(d,r)
    return book,base,unit_risks,asof,unit_shocks,replay


def run(panel):
    book,base,unit_risks,asof,unit_shocks,replay=observed_shocks(panel)
    m=panel[asof]
    save("observed-shock-replay.csv",replay)
    with (ROOT.parent/"data/firm_financials.csv").open() as f:
        entities=[r for r in csv.DictReader(f) if r["year"]=="2025"]
    with (ROOT/"quote-validation.csv").open() as f:
        quotes=list(csv.DictReader(f))
    half_spread=sum(float(q["mean_half_spread"])*int(q["held_out"]) for q in quotes)/sum(int(q["held_out"]) for q in quotes)
    with (ROOT/"us_institution_facts.csv").open() as f:
        facts={(r["period_end"],r["metric"]):float(r["value"]) for r in csv.DictReader(f) if r["filed"]<=asof}
    debt="LongTermDebtAndCapitalLeaseObligationsIncludingCurrentMaturities"
    average_debt=(facts["2024-12-31",debt]+facts["2025-12-31",debt])/2
    group_rate=facts["2025-12-31","InterestExpenseLongTermDebt"]/average_debt
    entities.append(dict(entity="JPMorgan Chase & Co.",unit="USD_10000",
                         equity=facts["2025-12-31","StockholdersEquity"]/10000))
    results=[]
    for entity in entities:
        equity=float(entity["equity"])*10000
        if entity["unit"]=="HKD_10000":
            equity*=base.usd_per_foreign
        # Illustrative desk budgets scaled to reported equity; fractions assumed.
        group=entity["entity"]=="JPMorgan Chase & Co."
        funding_rate=group_rate if group else m["SOFR"]/100
        cap=equity*6e-8
        liq=equity*2e-8
        for year in sorted({d[:4] for d,_ in unit_shocks}):
            shocks=[s for d,s in unit_shocks if d.startswith(year)]
            books=[]
            for x,h,y in product(range(4),repeat=3):
                if h>x:
                    continue
                lots=(x,h,y)
                funding=(12*x+8*h+25*y)*funding_rate
                losses=[max(0,max(-sum(n*a[j] for n,a in zip(lots,s)) for s in shocks)) for j in (0,1)]
                books.append(dict(lots=lots,capital=40*x+20*h+50*y,liquidity=12*x+8*h+25*y,
                                  funding=funding,transaction_cost=(x+.5*h)*half_spread,profit=3*x-h+2*y-funding-(x+.5*h)*half_spread,greeks=losses[0],full=losses[1]))
            for model,k,l in product(("greeks","full"),(False,True),(False,True)):
                pool=[b for b in books if b[model]<=90 and (not k or b["capital"]<=cap) and (not l or b["liquidity"]<=liq)]
                best=max(pool,key=lambda b:(b["profit"],-b["capital"],-b[model]))
                winners=[str(b["lots"]) for b in pool if b["profit"]==best["profit"]]
                results.append(dict(entity=entity["entity"],asof=asof,shock_year=year,scenario_count=len(shocks),
                                    funding_rate=funding_rate,scope="consolidated group" if group else "named entity",
                                    model=model,capital_cap=k,liquidity_cap=l,capital_reference=cap,
                                    liquidity_reference=liq,feasible_count=len(pool),feasible_books=";".join(str(b["lots"]) for b in pool),optimal_books=";".join(winners),
                                    statutory_capital=None,full_breach=max(0,best["full"]-90),**best))
    save("institution-scale-allocation.csv",results)
    return replay


if __name__=="__main__":
    run(market(*sys.argv[1:3]))
