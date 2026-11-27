"""The alert rule, kept apart from files and networks so it is easy to test.

One hour of one database is "suspicious" when it saw real traffic AND each
read query looked at a lot of rows on average. A query that scans a growing
table gets slower every day while the number of queries stays flat, so rows per
query climbs long before the daily limit (5M rows read) is reached.
"""

from dataclasses import dataclass

# Picked from the November 2026 incident (see README stage 1). Both are
# settings, not facts: new weeks of data may move them.
MIN_QUERIES = 100         # below this, one odd query can swing the average
MAX_ROWS_PER_QUERY = 100  # at or above this, something is scanning


@dataclass(frozen=True)
class Hour:
    """Usage of one database during one hour, as Cloudflare reports it."""

    hour_utc: str
    database: str
    rows_read: int
    read_queries: int


def rows_per_query(hour: Hour) -> float:
    """Average rows read per read query. 0 when there were no queries."""
    if hour.read_queries == 0:
        return 0.0
    return hour.rows_read / hour.read_queries


def should_alert(
    hour: Hour,
    min_queries: int = MIN_QUERIES,
    max_rows_per_query: float = MAX_ROWS_PER_QUERY,
) -> bool:
    """True when this hour looks like the November incident."""
    if hour.read_queries < min_queries:
        return False
    return rows_per_query(hour) >= max_rows_per_query
