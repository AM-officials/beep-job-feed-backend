# Beep Engineering assignment · Backend

Download [Beep_Backend_Review.zip](./Beep_Backend_Review.zip) and extract it. The ZIP contains the reviewed source, fixture data, the original starter tests, and the additional search and API tests. No external service is required.

```sh
cd beep-job-feed-backend
python -m pip install -r requirements-dev.txt
python -m pytest -q
python -m uvicorn jobfeed.api:app --port 8000
```

Try `GET /jobs?city=Pune&q=analyst` or open the local API docs at `http://127.0.0.1:8000/docs`.

See [NOTES.md](./NOTES.md) for the changes and [AI_PROMPTS.md](./AI_PROMPTS.md) for AI-use disclosure. The API has not been publicly deployed.
