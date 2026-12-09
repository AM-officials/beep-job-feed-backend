from copy import deepcopy
from unittest import IsolatedAsyncioTestCase, TestCase

from httpx import ASGITransport, AsyncClient

from jobfeed.api import app
from jobfeed.feed import search


def job(title, city, date, experience="0-2 yrs", company="Acme"):
    return {
        "title": title,
        "company": company,
        "city": city,
        "experience": experience,
        "posted_on": date,
    }


class SearchTests(TestCase):
    def test_filters_are_case_insensitive_and_return_canonical_city(self):
        jobs = [
            job("Data Analyst", "PUNE", "2026-11-08"),
            job("Business Analyst", "Pune", "2026-11-10", "1-3 years"),
            job("Senior Analyst", "Pune", "2026-11-12", "3+ years"),
            job("Analyst", "Mumbai", "2026-11-09"),
            job("Developer", "Pune", "2026-11-09"),
        ]
        self.assertEqual(
            [(row["title"], row["city"]) for row in search(jobs, " pUne ", " ANALYST ")],
            [("Business Analyst", "Pune"), ("Data Analyst", "Pune")],
        )
        self.assertEqual(search(jobs, city="Pune", role_contains="unknown"), [])

    def test_aliases_dedupe_to_newest_and_do_not_mutate_input(self):
        jobs = [
            job("Developer", "Bangalore", "2026-11-01"),
            job("Developer", "Bengaluru", "2026-11-09", company="Other"),
            job("developer", "BENGALURU", "2026-11-09", company=" acme "),
        ]
        original = deepcopy(jobs)
        rows = search(jobs, "bangalore")
        self.assertEqual([row["posted_on"] for row in rows], ["2026-11-09"] * 2)
        self.assertEqual([row["company"] for row in rows], ["Other", " acme "])
        self.assertEqual(jobs, original)

    def test_fresher_filter_can_be_disabled(self):
        jobs = [
            job("Developer", "Pune", "2026-11-10", "3+ years"),
            job("Developer", "Pune", "2026-11-09"),
            job("Analyst", "Pune", "2026-11-08", "Not disclosed"),
        ]
        self.assertEqual([row["experience"] for row in search(jobs)], ["0-2 yrs"])
        self.assertEqual(
            [row["experience"] for row in search(jobs, fresher_only=False)],
            ["3+ years", "Not disclosed"],
        )


class ApiTests(IsolatedAsyncioTestCase):
    async def test_assignment_example_returns_sorted_json(self):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            response = await client.get("/jobs", params={"city": "Pune", "q": "analyst"})
        self.assertEqual(response.status_code, 200)
        rows = response.json()
        self.assertTrue(rows)
        self.assertTrue(all(row["city"] == "Pune" for row in rows))
        self.assertTrue(all("analyst" in row["title"].casefold() for row in rows))
        dates = [row["posted_on"] for row in rows]
        self.assertEqual(dates, sorted(dates, reverse=True))

    async def test_no_results_and_invalid_bool(self):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            response = await client.get("/jobs", params={"city": "Atlantis"})
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json(), [])
            invalid = await client.get("/jobs?fresher_only=maybe")
            self.assertEqual(invalid.status_code, 422)
