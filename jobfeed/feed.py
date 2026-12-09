"""Load, clean, and search the fictional job feed."""

import json
import re
from pathlib import Path

DEFAULT_DATA = Path(__file__).resolve().parents[1] / "data" / "jobs.json"
CITY_ALIASES = {
    "bangalore": "Bengaluru",
    "gurgaon": "Gurugram",
    "delhi": "New Delhi",
    "navi mumbai": "Mumbai",
}


def load(path=DEFAULT_DATA):
    with open(path, encoding="utf-8") as source:
        return json.load(source)


def normalize_city(city):
    cleaned = " ".join(city.split())
    return CITY_ALIASES.get(cleaned.casefold(), cleaned.title())


def min_years(experience):
    """Return the lowest stated experience, or None when it is unknown."""
    text = experience.casefold()
    if re.search(r"\b(?:freshers?|interns?|internships?)\b", text):
        return 0
    numbers = re.findall(r"\d+", text)
    return min(map(int, numbers), default=None)


def is_fresher(job):
    """Jobs accepting candidates with 0 or 1 years count as fresher roles."""
    years = min_years(job["experience"])
    return years is not None and years <= 1


def dedupe(jobs):
    """Keep the first row for each company, title and normalized city."""
    seen, result = set(), []
    for job in jobs:
        key = (
            " ".join(job["company"].split()).casefold(),
            " ".join(job["title"].split()).casefold(),
            normalize_city(job["city"]).casefold(),
        )
        if key not in seen:
            seen.add(key)
            result.append(job)
    return result


def fresher_feed(jobs):
    return [
        dict(job, city=normalize_city(job["city"]))
        for job in dedupe(job for job in jobs if is_fresher(job))
    ]


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Return matching jobs, newest first, without changing the input rows."""
    city_filter = normalize_city(city) if city else ""
    role_filter = " ".join(role_contains.split()).casefold() if role_contains else ""
    matches = []
    for job in jobs:
        if fresher_only and not is_fresher(job):
            continue
        normalized_city = normalize_city(job["city"])
        if city_filter and normalized_city != city_filter:
            continue
        if role_filter and role_filter not in " ".join(job["title"].split()).casefold():
            continue
        matches.append(dict(job, city=normalized_city))

    # The data uses ISO YYYY-MM-DD dates. Sorting first keeps the newest duplicate.
    matches.sort(key=lambda job: job.get("posted_on") or "", reverse=True)
    return dedupe(matches)
