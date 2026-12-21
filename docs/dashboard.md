# Football data dashboard

Install: `pip install -e '.[dashboard]'`. Import data with an existing provider
(e.g. `python -m sportpulse bl1 2024`). Run `python -m sportpulse.dashboard`
and open http://127.0.0.1:8000. Both commands must use the same
SPORTPULSE_DATABASE setting. Use `--port 8080` if needed.

The local read-only dashboard shows saved fixture records, search, provider and score availability filters,
pagination, UTC observation history, and filtered CSV or JSON export. Export includes
all matching records (not just the visible page). CSV protects common spreadsheet formula
prefixes; JSON preserves original text and numeric/null types. Open /docs for the API reference.
Refresh reads SQLite, not external APIs; the polling worker should run separately.

Records from different providers have not been reconciled into canonical matches.
Score availability does not imply final match status. No live odds or guaranteed in-play data
are displayed. The server binds to localhost by default and provides no authentication;
do not expose it to the public internet without a deployment security review.
