"""Generate the standardized product examples and a historical replay figure."""
import csv
import sys
from math import exp
from matplotlib import pyplot as plt
from real_data.contracts import value
from real_data.pipeline import ROOT, market, save


def run(panel):
    fields=("SP500","VIXCLS","SOFR","DEXHKUS")
    day=max(d for d,r in panel.items() if all(f in r for f in fields))
    row=panel[day]
    m=dict(spot=row["SP500"],vol=row["VIXCLS"]/100,rate=row["SOFR"]/100,
           fx=1/row["DEXHKUS"],foreign_rate=.03)
    terms=dict(initial_spot=m["spot"],dividend=.015,fx_strike=m["fx"]*exp(m["rate"]-.03),fixed_rate=.04)
    families=("Vanilla Option","FX Forward","IRS","TRS","FCN","Snowball")
    save("standardized-contracts.csv",[dict(date=day,**m,**terms,**value(f,m,terms)) for f in families])
    with (ROOT/"observed-shock-replay.csv").open() as file:
        rows=list(csv.DictReader(file))
    years=sorted({r["end"][:4] for r in rows})
    errors=[[abs(float(r["full"])-float(r["greeks"])) for r in rows if r["end"].startswith(y)] for y in years]
    fig,ax=plt.subplots(figsize=(7,4))
    ax.boxplot(errors,tick_labels=years)
    ax.set(ylabel="Absolute approximation error (USD)",xlabel="Historical shock year",
           title="Fixed synthetic book under observed joint shocks",yscale="log")
    fig.tight_layout()
    fig.savefig(ROOT/"historical-errors.png",dpi=160)
    plt.close(fig)


if __name__=="__main__":
    run(market(*sys.argv[1:3]))
