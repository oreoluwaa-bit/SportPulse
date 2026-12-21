# SportPulse
Python-powered sports data extraction, web scraping, browser automation, live score monitoring and API integration engine.

## Local dashboard

Install with `pip install -e '.[dashboard]'`, import fixtures with `python -m sportpulse bl1 2024`, then run `python -m sportpulse.dashboard` and open http://127.0.0.1:8000. The dashboard reads the local SQLite database. See [dashboard documentation](docs/dashboard.md) and [polling documentation](docs/polling.md).
