# Public portfolio deployment

The public demo runs one Python/FastAPI web service on Render. It requires no provider
token, paid data subscription, worker service or persistent disk. Create a web service
from the main branch, choose Python, and use:

- Build: `pip install '.[dashboard]'`
- Start: `python -m sportpulse.public_demo`
- Health check: `/healthz`
- Port: supplied by Render via PORT (default 10000).

The demo seeds an isolated temporary SQLite database from the bundled historical
English Premier League 2024/25 snapshot, derived from
[OpenFootball](https://github.com/openfootball/football.json/blob/master/2024-25/en.1.json)
(source blob SHA 504f2e732fbc3c9caeb98e4382b13b094453b840).
OpenFootball dedicates its data to the public domain. The source match date and kickoff
time are not retained by the current fixture model. Each observation timestamp is the
demo database's import time, not historical match or event time. The website is read-only;
no live feed, live odds, continuous worker or persistent public score history is represented.
The database is rebuilt at startup, so ephemeral filesystem resets are safe for this demo.
Local import and polling functionality remain unchanged.

Free web services may cold-start after inactivity; see Render's current plan terms.
A continuously running production worker and durable shared database require a separate
deployment design and permission for source redistribution.

## Validation

Check `/healthz`, `/`, `/api/fixtures`, `/api/history` and both export formats.
The public snapshot must contain 380 scored historical records. Use GitHub Actions
Python CI and Integration CI before releasing. Do not expose provider tokens.
