from datetime import datetime
from difflib import SequenceMatcher


def parse_date(value: str) -> datetime | None:
    """Parse a date string in multiple formats. Returns None on failure."""
    for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y", "%Y/%m/%d", "%m/%d/%Y"):
        try:
            return datetime.strptime(value.strip(), fmt)
        except (ValueError, AttributeError):
            continue
    return None


def days_between(first: str, second: str) -> int:
    """Return absolute days between two date strings. Returns 999 on parse failure."""
    d1 = parse_date(first)
    d2 = parse_date(second)
    if d1 is None or d2 is None:
        return 999  # treat unparseable dates as very far apart (no match)
    return abs((d2 - d1).days)


def fuzzy_score(left: str, right: str) -> float:
    """Fuzzy similarity between two strings (0.0 – 1.0)."""
    if not left or not right:
        return 0.0
    return SequenceMatcher(None, left.lower().strip(), right.lower().strip()).ratio()
