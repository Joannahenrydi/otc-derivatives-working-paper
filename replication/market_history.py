"""Normalize FRED graph ZIP to a 2025 observation-date panel; preserve missing values."""
import csv
from datetime import date
from io import TextIOWrapper
from math import isfinite
from pathlib import Path
import sys
from zipfile import ZipFile

SERIES = ("SP500", "DEXHKUS", "DGS10", "BAMLH0A0HYM2", "DCOILWTICO")


def normalize(archive):
    panel = {}
    with ZipFile(archive) as bundle:
        for name in bundle.namelist():
            if not name.endswith(".csv"):
                continue
            with bundle.open(name) as source:
                for row in csv.DictReader(TextIOWrapper(source, encoding="utf-8-sig")):
                    day = date.fromisoformat(row.pop("observation_date"))
                    if day.year != 2025:
                        continue
                    values = panel.setdefault(day, {})
                    for series, value in row.items():
                        if series in values or series not in SERIES:
                            raise ValueError((day, series))
                        if value not in ("", ".") and not isfinite(float(value)):
                            raise ValueError((day, series, value))
                        values[series] = "" if value == "." else value
    counts = {s: sum(bool(row.get(s)) for row in panel.values()) for s in SERIES}
    if min(counts.values()) == 0:
        raise ValueError(counts)
    print("Available observations:", counts)
    print("Dates:", len(panel), "complete dates:", sum(all(r.get(s) for s in SERIES) for r in panel.values()))
    return panel


if __name__ == "__main__":
    panel = normalize(sys.argv[1])
    path = Path(__file__).parent / "data/market_history_2025.csv"
    with path.open("w", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=("observation_date", *SERIES))
        writer.writeheader()
        for day, values in sorted(panel.items()):
            writer.writerow(dict(observation_date=day, **values))
