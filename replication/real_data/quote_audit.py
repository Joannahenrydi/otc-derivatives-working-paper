"""Frozen strike holdout on Cboe samples 217 and 215; no vendor IV fields used."""
import csv
import io
import sys
from collections import defaultdict
from datetime import date
from statistics import mean
from zipfile import ZipFile
from pricing import implied_volatility, option_pv
from real_data.pipeline import market, save


def quotes(path, interval):
    with ZipFile(path) as outer:
        if interval:
            nested=next(n for n in outer.namelist() if "2022-02-02_0939.zip" in n)
            archive=ZipFile(io.BytesIO(outer.read(nested)))
            member=archive.namelist()[0]
        else:
            archive=outer
            member=next(n for n in archive.namelist() if n.endswith("_cgi_or_historical.csv"))
        with archive.open(member) as source:
            for r in csv.DictReader(io.TextIOWrapper(source)):
                if (r["root"],r["option_type"])!=("SPXW","C"):
                    continue
                day=(r["quote_datetime"] if interval else r["quote_date"])[:10]
                days=(date.fromisoformat(r["expiration"])-date.fromisoformat(day)).days
                suffix="" if interval else "_1545"
                k=float(r["strike"])
                s,b,a=(float(r[f+suffix]) for f in ("active_underlying_price","bid","ask"))
                if 7<=days<=180 and s>0 and 1<=k/s<=1.10 and 0<b<=a:
                    yield day,days,(k,s,b,a)


def predict(left,right,k,s,t,rate):
    vols=[implied_volatility((b+a)/2,spot,strike,rate,.015,t,"call") for strike,spot,b,a in (left,right)]
    weight=(k-left[0])/(right[0]-left[0])
    vol=vols[0]+weight*(vols[1]-vols[0])
    mid=lambda q:(q[2]+q[3])/2
    return option_pv(s,k,rate,.015,t,vol,"call"),mid(left)+weight*(mid(right)-mid(left))


def summarize(data,panel):
    groups=defaultdict(list)
    for day,days,q in data:
        groups[day,days].append(q)
    buckets=defaultdict(list)
    for (day,days),qs in sorted(groups.items()):
        qs.sort()
        if len({q[0] for q in qs})!=len(qs):
            raise ValueError("Duplicate strike in cross section")
        rate=panel[max(d for d in panel if d<day and "SOFR" in panel[d])]["SOFR"]/100
        for i in range(1,len(qs)-1,2):
            k,s,b,a=qs[i]
            left,right=qs[i-1],qs[i+1]
            for method,px in zip(("linear_iv","linear_price"),predict(left,right,k,s,days/365,rate)):
                obs=(px-(a+b)/2,b<=px<=a,a-b,min(k-left[0],right[0]-k))
                for group in ("all",f"tenor_{days}d","K/S<=1.02" if k/s<=1.02 else "K/S>1.02",
                              "spread<=0.5" if a-b<=.5 else "spread>0.5"):
                    buckets[day,method,group].append(obs)
    return [dict(date=d,method=m,group=g,n=len(rows),mae=mean(abs(x[0]) for x in rows),
                 bias=mean(x[0] for x in rows),inside=sum(x[1] for x in rows),
                 mean_spread=mean(x[2] for x in rows),mean_nearest_gap=mean(x[3] for x in rows))
            for (d,m,g),rows in sorted(buckets.items())]


if __name__=="__main__":
    panel=market(*sys.argv[3:5])
    save("quote-audit.csv",summarize(quotes(sys.argv[1],False),panel)+summarize(quotes(sys.argv[2],True),panel))
