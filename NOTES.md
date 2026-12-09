# What broke, what changed, what I left out
- Experience ranges used the last number, hiding eligible roles. They now use the lowest number.
- City aliases and duplicate keys were case-sensitive. Keys now normalize city, case, and whitespace.
- Duplicate identity is company + title + city, so tracking parameters do not affect grouping.
- Added case-insensitive search and a FastAPI GET /jobs endpoint, newest first.
- Kept the starter tests unchanged and added search and HTTP checks.
- Left out the frontend, database, and public deployment; the API runs locally on the supplied JSON.
