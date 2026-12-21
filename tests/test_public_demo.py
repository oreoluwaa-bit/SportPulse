import json
import csv
import io
from fastapi.testclient import TestClient
from sportpulse.public_demo import create_public_app

def test_public_demo_is_nonempty_read_only_and_attributed(monkeypatch, tmp_path):
    monkeypatch.setenv("SPORTPULSE_DATABASE", str(tmp_path / "private.db"))
    app = create_public_app()
    try:
        with TestClient(app) as client:
            assert client.get("/healthz").json() == {"status": "ok"}
            html = client.get("/")
            assert "Historical portfolio demo" in html.text
            assert "OpenFootball" in html.text
            assert html.headers["x-content-type-options"] == "nosniff"
            data = client.get("/api/fixtures").json()
            assert data["total"] == 380
            assert data["scored"] == 380
            assert data["providers"] == ["openfootball"]
            assert len(client.get("/api/export/json").json()) == 380
            assert len(list(csv.DictReader(io.StringIO(client.get("/api/export/csv").text)))) == 380
            assert client.post("/api/fixtures", json={}).status_code == 405
            assert client.get("/api/fixtures", params={"q":"Arsenal"}).json()["total"] == 38
            assert not (tmp_path / "private.db").exists()
    finally:
        app.state.demo_directory.cleanup()
