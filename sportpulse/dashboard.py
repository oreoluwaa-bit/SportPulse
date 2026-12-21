"""Read-only local dashboard and export API for collected fixtures."""
import argparse
import csv
import io
from dataclasses import asdict
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse, Response, JSONResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles

from .config import Settings
from .storage import Store

ASSETS = Path(__file__).with_name("dashboard_assets")
FIELDS = ("source", "external_id", "home", "away", "home_score", "away_score")


def scored(fixture):
    return fixture.home_score is not None and fixture.away_score is not None


def filter_fixtures(fixtures, source="", q="", score="any"):
    q = q.strip().casefold()
    return [
        f for f in fixtures
        if (not source or f.source == source)
        and (not q or q in f.home.casefold() or q in f.away.casefold())
        and (score == "any" or scored(f) == (score == "scored"))
    ]


def safe_csv_cell(value):
    # Protect spreadsheets from execution of data-provider-controlled formulas.
    if isinstance(value, str) and (
        value.lstrip().startswith(("=", "+", "-", "@"))
        or value.startswith(("\t", "\r", "\n"))
    ):
        return "'" + value
    return value


def csv_export(fixtures):
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer)
    writer.writerow(FIELDS)
    for fixture in fixtures:
        writer.writerow([safe_csv_cell(getattr(fixture, key)) for key in FIELDS])
    return buffer.getvalue()


def create_app(database=None, public_demo=False):
    store = Store(database if database is not None else Settings.from_env().database)
    app = FastAPI(title="SportPulse", version="0.6.0", docs_url="/docs")
    app.mount("/assets", StaticFiles(directory=ASSETS), name="assets")

    @app.middleware("http")
    async def response_headers(request, call_next):
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "no-referrer"
        return response

    @app.get("/healthz")
    def health():
        # Verify the initialized local database is readable.
        try:
            store.fixtures()
        except Exception:
            raise HTTPException(503, "Database unavailable")
        return {"status": "ok"}

    @app.get("/", include_in_schema=False)
    def dashboard():
        if public_demo:
            notice = ('<aside class="demo-notice"><strong>Historical portfolio demo</strong>'
                      '<span>English Premier League 2024/25 · '
                      'Source: <a href="https://github.com/openfootball/football.json">OpenFootball</a> (public domain). '
                      'Snapshot data, not live scores. History timestamps reflect demo import time.</span></aside>')
            return HTMLResponse((ASSETS / "index.html").read_text(encoding="utf-8").replace("<!-- DEMO_NOTICE -->", notice))
        return FileResponse(ASSETS / "index.html")

    @app.get("/api/fixtures")
    def fixtures(source: str = Query("", max_length=100), q: str = Query("", max_length=200),
                 score: str = Query("any", pattern="^(any|scored|unscored)$"),
                 page: int = Query(1, ge=1), limit: int = Query(25, ge=1, le=100)):
        all_rows = store.fixtures()
        rows = filter_fixtures(all_rows, source, q, score)
        offset = (page - 1) * limit
        with_score = sum(scored(f) for f in rows)
        return {
            "items": [asdict(f) for f in rows[offset:offset + limit]],
            "total": len(rows), "page": page, "limit": limit,
            "scored": with_score, "unscored": len(rows) - with_score,
            "providers": sorted({f.source for f in all_rows}),
        }

    @app.get("/api/history")
    def history(source: str = Query(..., min_length=1, max_length=100),
                external_id: str = Query(..., min_length=1, max_length=1000)):
        rows = store.history(source, external_id)
        if not rows:
            raise HTTPException(404, "Fixture not found")
        return {"items": [{"observed_at": stamp, **asdict(f)} for stamp, f in rows]}

    @app.get("/api/export/{format}")
    def export(format: str, source: str = Query("", max_length=100), q: str = Query("", max_length=200),
               score: str = Query("any", pattern="^(any|scored|unscored)$")):
        rows = filter_fixtures(store.fixtures(), source, q, score)
        if format == "json":
            return JSONResponse([asdict(f) for f in rows], headers={"Content-Disposition": 'attachment; filename="sportpulse-fixtures.json"'})
        if format == "csv":
            return Response(csv_export(rows), media_type="text/csv", headers={"Content-Disposition": 'attachment; filename="sportpulse-fixtures.csv"'})
        raise HTTPException(404, "Supported formats: csv, json")

    return app


def main(argv=None):
    import uvicorn
    parser = argparse.ArgumentParser(description="Run the local SportPulse dashboard")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args(argv)
    if not 1 <= args.port <= 65535:
        parser.error("port must be between 1 and 65535")
    uvicorn.run(create_app(), host="127.0.0.1", port=args.port)


if __name__ == "__main__":
    main()
