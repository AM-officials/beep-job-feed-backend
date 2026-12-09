"""HTTP wrapper around the job-feed search."""

from functools import lru_cache

from fastapi import FastAPI

from jobfeed.feed import load, search

app = FastAPI(title="Beep Job Feed")


@lru_cache(maxsize=1)
def _jobs():
    return load()


@app.get("/jobs")
def get_jobs(city: str | None = None, q: str | None = None, fresher_only: bool = True):
    return search(_jobs(), city=city, role_contains=q, fresher_only=fresher_only)
