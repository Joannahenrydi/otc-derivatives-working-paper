"""Standardized one-year, single-underlier research contracts. Output in USD."""
from math import exp, sqrt
from random import Random
from statistics import mean, stdev
from pricing import forward_pv, option_pv, swap_legs


def value(family, market, terms, paths=4000, seed=17):
    """Market contains spot, volatility, rate, FX USD/HKD and foreign_rate."""
    s,v,r=market["spot"],market["vol"],market["rate"]
    k,q=terms["initial_spot"],terms["dividend"]
    if family=="Vanilla Option":
        pv=option_pv(s,k,r,q,1,v,"call")
    elif family=="FX Forward":
        pv=1000*forward_pv(market["fx"],terms["fx_strike"],r,market["foreign_rate"],1)
    elif family=="IRS":
        schedule=[(i/4,(i+1)/4,(i+1)/4,.25) for i in range(4)]
        curve=lambda t:exp(-r*t)
        pv=sum(x[2] for x in swap_legs(schedule,schedule,curve,curve,terms["fixed_rate"],1000))
    elif family=="TRS":
        # Receive terminal equity total return (dividends reinvested), pay fixed funding.
        pv=1000*(s/k-exp(-r)*(1+terms["fixed_rate"]))
    elif family in ("FCN","Snowball"):
        rng=Random(seed)
        samples=[]
        for _ in range(paths):
            level=s
            knocked_in=False
            payoff=0
            for month in range(1,13):
                level*=exp((r-q-v*v/2)/12+v/sqrt(12)*rng.gauss(0,1))
                knocked_in |= level < .75*k
                if family=="Snowball" and month>=3 and level>=k:
                    payoff=1000*(1+.08*month/12)*exp(-r*month/12)
                    break
            else:
                redemption=min(1,level/k) if knocked_in else 1
                coupon=.08 if family=="FCN" or not knocked_in else 0
                payoff=1000*(redemption+coupon)*exp(-r)
            samples.append(payoff)
        return dict(family=family,pv_usd=mean(samples),mc_se=stdev(samples)/sqrt(paths))
    else:
        raise ValueError(family)
    return dict(family=family,pv_usd=pv,mc_se=0.)
