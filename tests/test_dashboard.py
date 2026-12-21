import csv
import io
import pytest
from fastapi.testclient import TestClient
from sportpulse.dashboard import create_app
from sportpulse.models import Fixture
from sportpulse.storage import Store

@pytest.fixture
def client(tmp_path):
    path = tmp_path / "scores.db"
    store = Store(path)
    store.save_many([Fixture("alpha", "a/1", "Team A", "Team B"),
                     Fixture("beta", "2", "=1+1", "Team C", 0, 1)])
    store.save(Fixture("alpha", "a/1", "Team A", "Team B", 2, 0))
    return TestClient(create_app(path))

def test_dashboard_assets(client):
    assert "Football fixtures" in client.get("/").text
    assert client.get("/assets/styles.css").status_code == 200
    assert client.get("/assets/app.js").status_code == 200

def test_filters_pagination_and_counts(client):
    body = client.get("/api/fixtures", params={"limit": 1}).json()
    assert body["total"] == 2 and body["scored"] == 2 and len(body["items"]) == 1
    assert body["providers"] == ["alpha", "beta"]
    result = client.get("/api/fixtures", params={"source": "alpha", "q": "team a"}).json()
    assert result["total"] == 1 and result["items"][0]["external_id"] == "a/1"
    assert client.get("/api/fixtures", params={"score": "unscored"}).json()["total"] == 0
    assert client.get("/api/fixtures", params={"limit": 101}).status_code == 422

def test_history_and_missing(client):
    result = client.get("/api/history", params={"source": "alpha", "external_id": "a/1"}).json()
    assert [item["home_score"] for item in result["items"]] == [None, 2]
    assert client.get("/api/history", params={"source": "alpha", "external_id": "missing"}).status_code == 404

def test_filtered_exports_and_formula_protection(client):
    response = client.get("/api/export/csv", params={"source": "beta"})
    rows = list(csv.DictReader(io.StringIO(response.text)))
    assert len(rows) == 1 and rows[0]["home"] == "'=1+1"
    assert "attachment" in response.headers["content-disposition"]
    data = client.get("/api/export/json", params={"source": "beta"}).json()
    assert data[0]["home"] == "=1+1" and data[0]["home_score"] == 0
    assert client.get("/api/export/xml").status_code == 404

def test_empty_database(tmp_path):
    client = TestClient(create_app(tmp_path / "empty.db"))
    assert client.get("/api/fixtures").json()["total"] == 0
    assert client.get("/api/export/json").json() == []
