# SportPulse

Python sports data automation portfolio: API integration, browser automation,
scheduled fixture imports, transactional SQLite history, FastAPI dashboard and
filtered CSV/JSON exports.

[![Python CI](https://github.com/oreoluwaa-bit/SportPulse/actions/workflows/ci.yml/badge.svg)](https://github.com/oreoluwaa-bit/SportPulse/actions/workflows/ci.yml)
[![Integration CI](https://github.com/oreoluwaa-bit/SportPulse/actions/workflows/integration.yml/badge.svg)](https://github.com/oreoluwaa-bit/SportPulse/actions/workflows/integration.yml)

## Quick start

```sh
pip install -e '.[dashboard]'
python -m sportpulse bl1 2024
python -m sportpulse.dashboard
```

Open http://127.0.0.1:8000. For a reproducible historical-data demo with no
API credentials, run `python -m sportpulse.public_demo` (defaults to port 10000).

## Architecture

Provider adapters → normalization → recurring polling with retry/backoff →
transactional SQLite fixture and observation history → read-only FastAPI →
responsive web dashboard and filtered exports.

- OpenLigaDB, OpenFootball and credentialed Football-Data.org adapters.
- Requests / BeautifulSoup, Selenium and Playwright extraction clients.
- Unit and browser/API integration tests via GitHub Actions.
- Public demo uses a bundled OpenFootball historical dataset (public domain).
  Live odds, unrestricted website scraping and guaranteed in-play scores are
  not implemented; public demo has no continuously running collector.

## Documentation

- [Dashboard](docs/dashboard.md)
- [Scheduled collection](docs/polling.md)
- [Scraping](docs/scraping.md)
- [Public deployment](docs/deployment.md)

```sh
pip install -e '.[dev]' -r requirements-scraping.txt
python -m pytest tests -q
```

Use only provider-authorized data and keep API credentials out of the repository.
