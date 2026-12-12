"""Process public source archives. Raw vendor files stay outside Git."""
import csv
import hashlib
import io
import json
import sys
from collections import defaultdict
from datetime import date, datetime
from math import isfinite
from pathlib import Path
from zoneinfo import ZoneInfo
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
START, END = "2015-01-01", "2026-12-12"


def save(name, rows):
    with (ROOT/name).open("w", newline="") as f:
        writer = csv.DictWriter(f, rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def market(fred, stock):
    panel = defaultdict(dict)
    with ZipFile(fred) as archive:
        for name in archive.namelist():
            if not name.endswith(".csv"):
                continue
            for row in csv.DictReader(io.TextIOWrapper(archive.open(name))):
                day = row.pop("observation_date")
                if START <= day <= END:
                    for key, raw in row.items():
                        if raw not in ("", "."):
                            value = float(raw)
                            if key in panel[day] or not isfinite(value):
                                raise ValueError((day,key,raw))
                            panel[day][key] = value
    quote = json.loads(Path(stock).read_text())["chart"]["result"][0]
    for ts, close in zip(quote["timestamp"], quote["indicators"]["quote"][0]["close"], strict=True):
        day = datetime.fromtimestamp(ts,ZoneInfo("America/New_York")).date().isoformat()
        if START <= day <= END and close is not None:
            panel[day]["JPM"] = close
    return dict(sorted(panel.items()))


def financials(path):
    facts = json.loads(Path(path).read_text())["facts"]["us-gaap"]
    tags = ("Assets","Liabilities","StockholdersEquity","NetIncomeLoss","CashAndDueFromBanks",
            "InterestExpense","InterestExpenseLongTermDebt","LongTermDebtAndCapitalLeaseObligationsIncludingCurrentMaturities",
            "DerivativeNotionalAmount","DerivativeAssets","DerivativeLiabilities")
    rows = []
    for tag in tags:
        seen=set()
        for f in sorted(facts[tag]["units"]["USD"],key=lambda x:x["filed"]):
            day=f["end"]
            if not START<=day<=END or f["filed"]>END or f["form"] not in ("10-K","10-Q"):
                continue
            if day[5:] not in ("06-30","12-31"):
                continue
            if "start" in f and f["start"]!=day[:4]+"-01-01":
                continue
            if day in seen:
                continue
            seen.add(day)
            rows.append(dict(entity="JPMorgan Chase & Co.",scope="consolidated group",period_end=day,
                             period_start=f.get("start",""),metric=tag,value=f["val"],unit="USD",
                             filed=f["filed"],form=f["form"],accession=f["accn"],page="",
                             source="https://www.sec.gov/Archives/edgar/data/19617/"+f["accn"].replace("-","")+"/"))
    return rows


if __name__=="__main__":
    fred,stock,sec=sys.argv[1:4]
    panel=market(fred,stock)
    coverage=[]
    for field in sorted(set().union(*(r.keys() for r in panel.values()))):
        days=[d for d,r in panel.items() if field in r]
        coverage.append(dict(series=field,first=days[0],last=days[-1],observations=len(days),
                             union_dates=len(panel),missing_on_union=len(panel)-len(days)))
    save("coverage.csv",coverage)
    save("us_institution_facts.csv",financials(sec))
    (ROOT/"input-hashes.json").write_text(json.dumps({k:hashlib.sha256(Path(v).read_bytes()).hexdigest()
            for k,v in zip(("fred","jpm_stock","sec"),(fred,stock,sec))},indent=2)+"\n")
