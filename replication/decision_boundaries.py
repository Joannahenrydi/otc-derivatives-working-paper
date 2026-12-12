"""Profit-maximizing sets, factorial resource constraints and exact step regions."""
from itertools import product
from model_validation import ROOT, write
from regime_comparison import best, liquidity
from risk_limits import candidates


def holding(p):
    return "/".join(str(p[k]) for k in ("calls","half_call_hedges","receivables"))


def audit(pool, model, limit):
    chosen = best(pool,model,limit)
    winners = [p for p in pool if p[model+"_loss"] <= limit and p["profit"] == chosen["profit"]]
    breach = max(0,chosen["full_loss"]-limit)
    return dict(selected=holding(chosen), optimal_books=";".join(map(holding,winners)),
                optimal_count=len(winners), profit=chosen["profit"],
                feasible_profit=None if breach else chosen["profit"], capital=chosen["capital"],
                liquidity=liquidity(chosen), measured_loss=chosen[model+"_loss"],
                full_loss=chosen["full_loss"], full_breach=breach)


def factorial():
    for scale in (.5,1,2):
        books=list(candidates(scale))
        for limit,model,cap,liq in product((90,180,270),("greeks","full"),(False,True),(False,True)):
            pool=[p for p in books if (not cap or p["capital"]<=120) and (not liq or liquidity(p)<=40)]
            yield dict(scale=scale,limit=limit,model=model,capital_cap=cap,liquidity_cap=liq,
                       **audit(pool,model,limit))


def plot(books):
    import matplotlib.pyplot as plt
    from matplotlib.colors import BoundaryNorm, ListedColormap
    from matplotlib.patches import Patch
    models=("greeks","full")
    # Feasibility changes only when a candidate's capital or measured loss is reached.
    xs=sorted({0,161}|{p["capital"] for p in books if p["capital"]<=160})
    ys=sorted({0,301}|{p[m+"_loss"] for p in books for m in models if p[m+"_loss"]<=300})
    tables=[]
    labels=[]
    for m in models:
        table=[]
        for y in ys[:-1]:
            row=[]
            for x in xs[:-1]:
                key=holding(best([p for p in books if p["capital"]<=x],m,y))
                if key not in labels:
                    labels.append(key)
                row.append(labels.index(key))
            table.append(row)
        tables.append(table)
    colors=plt.get_cmap("tab20").colors[:len(labels)]
    cmap=ListedColormap(colors)
    norm=BoundaryNorm(range(len(labels)+1),len(labels))
    fig,axs=plt.subplots(1,2,figsize=(11,5),sharey=True)
    for ax,m,table in zip(axs,models,tables):
        ax.pcolormesh(xs,ys,table,cmap=cmap,norm=norm)
        ax.set(title={"greeks":"Greeks","full":"Full revaluation"}[m],xlabel="Capital budget (USD)",xlim=(0,160),ylim=(0,300))
    axs[0].set_ylabel("Stress loss limit (USD)")
    fig.legend([Patch(color=c) for c in colors],labels,title="Lots: calls / half-call hedges / receivables",loc="lower center",ncol=5)
    fig.subplots_adjust(bottom=.26)
    fig.savefig(ROOT/"decision-boundaries.png",dpi=160)
    plt.close(fig)


if __name__=="__main__":
    books=list(candidates())
    rows=[]
    for cap,limit,m in product((80,120,160),range(50,301,5),("greeks","full")):
        rows.append(dict(capital_budget=cap,limit=limit,model=m,
                         **audit([p for p in books if p["capital"]<=cap],m,limit)))
    write("optimal-sets.csv",rows)
    write("factorial-regimes.csv",list(factorial()))
    plot(books)
