from sportpulse.providers.openligadb import OpenLigaDB

def test_live_bundesliga():
    fixtures = OpenLigaDB().fetch('bl1', 2024)
    assert len(fixtures) > 0
    assert all(f.home and f.away for f in fixtures)

from sportpulse.providers.openfootball import OpenFootball

def test_openfootball_live():
    fixtures = OpenFootball().fetch('en.1', 2024)
    assert fixtures
    assert all(f.home and f.away for f in fixtures)

import os
import pytest
from sportpulse.providers.football_data import FootballData

@pytest.mark.skipif(not os.getenv('FOOTBALL_DATA_TOKEN'), reason='API token unavailable')
def test_football_data_live():
    fixtures = FootballData().fetch('PL', 2026)
    assert fixtures
    assert all(f.home and f.away for f in fixtures)

def test_imported_football_data_reaches_dashboard(tmp_path):
    import csv
    import io
    from fastapi.testclient import TestClient
    from sportpulse.dashboard import create_app
    from sportpulse.storage import Store

    fixtures = OpenLigaDB().fetch("bl1", 2024)
    assert fixtures and any(f.home_score is not None and f.away_score is not None for f in fixtures)
    path = tmp_path / "real-scores.db"
    Store(path).save_many(fixtures)
    with TestClient(create_app(path)) as client:
        overview = client.get("/api/fixtures", params={"source": "openligadb"}).json()
        assert overview["total"] == len({f.external_id for f in fixtures})
        assert overview["scored"] > 0
        match = fixtures[0]
        exported = client.get("/api/export/json", params={"source": match.source}).json()
        assert any(f["external_id"] == match.external_id and f["home"] == match.home and f["away_score"] == match.away_score for f in exported)
        csv_response = client.get("/api/export/csv", params={"source": match.source})
        assert len(list(csv.DictReader(io.StringIO(csv_response.text)))) == overview["total"]
        history = client.get("/api/history", params={"source": match.source, "external_id": match.external_id}).json()
        assert history["items"][-1]["home"] == match.home
