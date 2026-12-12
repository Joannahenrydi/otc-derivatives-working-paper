"""Cross-sectional SPXW call smile validation at the Cboe 15:45 snapshot."""
import csv
import io
import sys
from collections import defaultdict
from datetime import date
from statistics import mean
from zipfile import ZipFile
from pricing import implied_volatility, option_pv
from real_data.pipeline import save


def calibrate(archive, rate):
    groups=defaultdict(list)
    with ZipFile(archive) as z:
        member=next(n for n in z.namelist() if n.endswith("_cgi_or_historical.csv"))
        for r in csv.DictReader(io.TextIOWrapper(z.open(member))):
            if (r["root"],r["option_type"])!=("SPXW","C"):
                continue
            days=(date.fromisoformat(r["expiration"])-date.fromisoformat(r["quote_date"])).days
            s,k,b,a=map(float,(r["active_underlying_price_1545"],r["strike"],r["bid_1545"],r["ask_1545"]))
            if 7<=days<=180 and s>0 and 1<=k/s<=1.10 and 0<b<=a:
                groups[days].append((k,s,b,a))
    results=[]
    for days, quotes in sorted(groups.items()):
        quotes.sort()
        # Even indices form the training smile. Test only bracketed odd strikes.
        for i in range(1,len(quotes)-1,2):
            t=days/365
            k,s,b,a=quotes[i]
            vols=[]
            for strike,spot,bid,ask in (quotes[i-1],quotes[i+1]):
                vols.append(implied_volatility((bid+ask)/2,spot,strike,rate,.015,t,"call"))
            fraction=(k-quotes[i-1][0])/(quotes[i+1][0]-quotes[i-1][0])
            vol=vols[0]+fraction*(vols[1]-vols[0])
            px=option_pv(s,k,rate,.015,t,vol,"call")
            results.append(dict(days=days,half_spread=(a-b)/2,error_points=px-(a+b)/2,inside=b<=px<=a))
    return [dict(days=d,held_out=len(rows),mae_points=mean(abs(r["error_points"]) for r in rows),
                 mean_half_spread=mean(r["half_spread"] for r in rows),inside_count=sum(r["inside"] for r in rows)) for d in sorted({r["days"] for r in results})
            if (rows:=[r for r in results if r["days"]==d])]


if __name__=="__main__":
    from real_data.pipeline import market
    panel=market(*sys.argv[2:4])
    # SOFR published on quote morning reflects the preceding business day.
    save("quote-validation.csv",calibrate(sys.argv[1],panel["2023-08-24"]["SOFR"]/100))
