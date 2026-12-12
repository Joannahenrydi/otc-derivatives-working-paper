"""Download public inputs to a user-selected local directory."""
import argparse
import os
from pathlib import Path
from subprocess import run

URLS={
    "fred.zip":"https://fred.stlouisfed.org/graph/fredgraph.csv?id=SP500,VIXCLS,DGS10,BAMLH0A0HYM2,DEXHKUS,DCOILWTICO,SOFR&cosd=2015-01-01&coed=2026-12-12",
    "stock.json":"https://query1.finance.yahoo.com/v8/finance/chart/JPM?period1=1420070400&period2=1797120000&interval=1d",
    "sec.json":"https://data.sec.gov/api/xbrl/companyfacts/CIK0000019617.json",
    "intervals.zip":"https://datashop.cboe.com/download/sample/215",
    "options.zip":"https://datashop.cboe.com/download/sample/217",
}

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("directory",type=Path)
    parser.add_argument("--contact",required=True,help="User agent with contact email for SEC requests")
    args=parser.parse_args()
    args.directory.mkdir(parents=True,exist_ok=True)
    for name,url in URLS.items():
        temp=args.directory/(name+".part")
        run(["curl","-fLsS","--retry","2","--max-time","120","-A",args.contact,"-o",str(temp),url],check=True)
        os.replace(temp,args.directory/name)
