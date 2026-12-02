"""Check that data/resources.csv is well-formed.

Run from the repo root:
    python data/validate_resources.py

Uses only the Python standard library. Exits with code 1 if any row is
invalid, so it can also run in CI later.
"""

import csv
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path

CSV_PATH = Path(__file__).parent / "resources.csv"

EXPECTED_COLUMNS = [
    "id", "name", "category", "services", "eligibility", "service_zips",
    "languages", "days_open", "hours", "walk_in", "documents_needed",
    "address", "phone", "last_verified",
]
CATEGORIES = {
    "food", "housing", "benefits", "health", "family", "legal",
    "utilities", "employment", "transportation", "other",
}
# Fictional Riverbend ZIPs. Real US ZIP codes start at 00501, so these can't
# be confused with a real place.
ZIPS = {"00101", "00102", "00103", "00104", "00105", "00106"}
LANGUAGES = {"en", "es", "vi", "ar"}
DAYS = {"Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"}

ID_RE = re.compile(r"^R\d{3}$")
# "24h", or "HH:MM-HH:MM". An end time earlier than the start time means an
# overnight program (for example, a shelter open 18:00-08:00).
HOURS_RE = re.compile(r"^(24h|([01]\d|2[0-3]):[0-5]\d-([01]\d|2[0-3]):[0-5]\d)$")
# 555-0100 to 555-0199 is reserved for fictional use, so no real person gets called.
PHONE_RE = re.compile(r"^\(555\) 555-01\d\d$")


def split_list(value):
    """Turn 'en;es' into ['en', 'es']."""
    return [part.strip() for part in value.split(";") if part.strip()]


def check_row(row):
    """Return a list of problems with one row (empty list = valid)."""
    problems = []

    for column in EXPECTED_COLUMNS:
        if not (row.get(column) or "").strip():
            problems.append(f"'{column}' is empty")

    if not ID_RE.match(row["id"]):
        problems.append(f"id '{row['id']}' should look like R001")
    if row["category"] not in CATEGORIES:
        problems.append(f"unknown category '{row['category']}'")

    for label, value, allowed in [
        ("ZIP", row["service_zips"], ZIPS),
        ("language", row["languages"], LANGUAGES),
        ("day", row["days_open"], DAYS),
    ]:
        for item in split_list(value):
            if item not in allowed:
                problems.append(f"unknown {label} '{item}'")

    if not HOURS_RE.match(row["hours"]):
        problems.append(f"hours '{row['hours']}' should be 24h or HH:MM-HH:MM")
    if row["walk_in"] not in {"yes", "no"}:
        problems.append("walk_in should be yes or no")
    if not PHONE_RE.match(row["phone"]):
        problems.append(f"phone '{row['phone']}' should be (555) 555-01XX")

    try:
        verified = date.fromisoformat(row["last_verified"])
        if verified > date.today():
            problems.append("last_verified is in the future")
    except ValueError:
        problems.append(f"last_verified '{row['last_verified']}' is not YYYY-MM-DD")

    return problems


def main():
    with CSV_PATH.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != EXPECTED_COLUMNS:
            print(f"Header mismatch.\n  expected: {EXPECTED_COLUMNS}\n  got:      {reader.fieldnames}")
            sys.exit(1)
        rows = list(reader)

    error_count = 0
    ids = Counter(row["id"] for row in rows)
    for dup_id, count in ids.items():
        if count > 1:
            print(f"{dup_id}: id used {count} times")
            error_count += 1

    # Line 1 is the header, so the first data row is line 2.
    for line_number, row in enumerate(rows, start=2):
        if None in row:  # DictReader puts extra cells under the key None
            print(f"line {line_number}: too many cells (check for an unquoted comma)")
            error_count += 1
            continue
        for problem in check_row(row):
            print(f"line {line_number} ({row['id']}): {problem}")
            error_count += 1

    categories = Counter(row["category"] for row in rows)
    print(f"\n{len(rows)} resources")
    print("by category:", ", ".join(f"{c}={n}" for c, n in categories.most_common()))

    if error_count:
        print(f"\nFAILED: {error_count} problem(s)")
        sys.exit(1)
    print("\nOK: all rows valid")


if __name__ == "__main__":
    main()
