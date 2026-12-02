"""Load the vetted resource list and search it.

This module never calls Claude. It is plain Python that Claude reaches
through the `search_resources` tool, so every fact Claude sees comes
from data/resources.csv.
"""

import csv
from datetime import time
from pathlib import Path

CSV_PATH = Path(__file__).resolve().parents[2] / "data" / "resources.csv"

CATEGORIES = [
    "food", "housing", "benefits", "health", "family", "legal",
    "utilities", "employment", "transportation", "other",
]
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
LIST_COLUMNS = ["service_zips", "languages", "days_open"]
MAX_RESULTS = 10


def load_resources(path=CSV_PATH):
    """Read the CSV once and return {id: resource_dict}.

    Semicolon columns like "en;es" become lists like ["en", "es"], so the
    rest of the code never has to split strings.
    """
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    resources = {}
    for row in rows:
        for column in LIST_COLUMNS:
            row[column] = [part.strip() for part in row[column].split(";") if part.strip()]
        resources[row["id"]] = row
    return resources


# Loaded once at import time and kept in memory (no database).
RESOURCES = load_resources()


def _parse_hhmm(value):
    hours, minutes = value.split(":")
    return time(int(hours), int(minutes))


def is_open_at(resource, day, at_time):
    """True if the resource is open on `day` ("Mon".."Sun") at `at_time` (HH:MM).

    Handles "24h" and overnight hours like 18:00-08:00. Simplification: an
    overnight program is counted as open only on the days it lists, so a
    shelter listed for Mon at 18:00-08:00 is "open" Mon 02:00 too. Fine for
    a demo; real data would need per-day hours.
    """
    if day not in resource["days_open"]:
        return False
    if resource["hours"] == "24h":
        return True
    start_text, end_text = resource["hours"].split("-")
    start, end = _parse_hhmm(start_text), _parse_hhmm(end_text)
    now = _parse_hhmm(at_time)
    if start <= end:
        return start <= now < end
    return now >= start or now < end  # overnight, e.g. 18:00-08:00


def search_resources(
    category=None,
    zip_code=None,
    language=None,
    open_day=None,
    open_at=None,
    walk_in_only=False,
    resources=None,
):
    """Filter resources. Every argument is optional; None means "any".

    Returns a list of resource dicts (at most MAX_RESULTS). Raises
    ValueError with a readable message for bad input, which the caller
    sends back to Claude as a tool error so it can retry.
    """
    resources = RESOURCES if resources is None else resources

    if category is not None and category not in CATEGORIES:
        raise ValueError(f"Unknown category '{category}'. Use one of: {', '.join(CATEGORIES)}")
    if open_day is not None and open_day not in DAYS:
        raise ValueError(f"Unknown day '{open_day}'. Use one of: {', '.join(DAYS)}")
    if open_at is not None:
        if open_day is None:
            raise ValueError("open_at needs open_day too")
        try:
            _parse_hhmm(open_at)
        except ValueError:
            raise ValueError(f"open_at '{open_at}' should be HH:MM in 24-hour time") from None

    matches = []
    for resource in resources.values():
        if category and resource["category"] != category:
            continue
        if zip_code and zip_code not in resource["service_zips"]:
            continue
        if language and language not in resource["languages"]:
            continue
        if open_day and open_at and not is_open_at(resource, open_day, open_at):
            continue
        if open_day and not open_at and open_day not in resource["days_open"]:
            continue
        if walk_in_only and resource["walk_in"] != "yes":
            continue
        matches.append(resource)
    return matches[:MAX_RESULTS]
