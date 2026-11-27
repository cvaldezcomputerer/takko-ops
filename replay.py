"""Replay saved hourly usage and print every hour the rule would alert on.

Usage:
    python3 replay.py                      # the saved November data
    python3 replay.py --no-floor           # see why the query floor exists
    python3 replay.py path/to/other.csv
"""

import argparse
import csv
from pathlib import Path

from usage_watch.rule import Hour, rows_per_query, should_alert

HERE = Path(__file__).parent
DEFAULT_FILE = HERE / "fixtures" / "d1-hourly.csv"


def read_hours(path: Path) -> list[Hour]:
    """Turn each CSV row into an Hour. Columns we do not need are ignored."""
    with path.open(newline="") as f:
        return [
            Hour(
                hour_utc=row["hour_utc"],
                database=row["database"],
                rows_read=int(row["rows_read"]),
                read_queries=int(row["read_queries"]),
            )
            for row in csv.DictReader(f)
        ]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("file", nargs="?", type=Path, default=DEFAULT_FILE)
    parser.add_argument("--no-floor", action="store_true",
                        help="drop the minimum-queries floor")
    args = parser.parse_args()

    hours = read_hours(args.file)
    options = {"min_queries": 0} if args.no_floor else {}
    alerts = [h for h in hours if should_alert(h, **options)]

    print(f"{len(hours)} hours read, {len(alerts)} would alert\n")
    print(f"{'hour (UTC)':<22}{'database':<10}{'queries':>9}{'rows':>11}{'rows/query':>12}")
    for h in alerts:
        print(f"{h.hour_utc:<22}{h.database:<10}{h.read_queries:>9,}"
              f"{h.rows_read:>11,}{rows_per_query(h):>12,.0f}")
    if alerts:
        print(f"\nFirst alert: {alerts[0].hour_utc}")


if __name__ == "__main__":
    main()
