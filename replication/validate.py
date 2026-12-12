import csv
from datetime import date
from pathlib import Path

data = Path(__file__).parent / "data"


def records(name, key):
    with (data / name).open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    ids = [row[key] for row in rows]
    assert rows and len(ids) == len(set(ids)), name
    assert all(all(row.values()) for row in rows), name
    return rows


events = records("events.csv", "event_id")
for event in events:
    date.fromisoformat(event["date"])
event_ids = {event["event_id"] for event in events}
provisions = records("provisions.csv", "id")
assert all(row["event_id"] in event_ids for row in provisions)
print(f"Validated {len(events)} events and {len(provisions)} provisions.")
