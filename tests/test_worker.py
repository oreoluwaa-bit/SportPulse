from urllib.error import HTTPError, URLError
import pytest
from sportpulse import __main__ as cli
from sportpulse.models import Fixture
from sportpulse.storage import Store
from sportpulse.polling import poll

def test_cli_one_shot_and_poll(monkeypatch, tmp_path):
    path = tmp_path / "worker.db"
    monkeypatch.setenv("SPORTPULSE_DATABASE", str(path))
    class Provider:
        def fetch(self, league, season):
            assert (league, season) == ("bl1", 2024)
            return [Fixture("demo", "1", "A", "B", 2, 0)]
    monkeypatch.setattr(cli, "OpenLigaDB", Provider)
    assert cli.main(["bl1", "2024"]) == 0
    assert cli.main(["bl1", "2024", "--poll", "60", "--cycles", "1"]) == 0
    assert len(Store(path).history("demo", "1")) == 1

def test_rate_limit_stops_worker(tmp_path):
    class Provider:
        def fetch(self, *args):
            raise HTTPError("https://example.com", 429, "limited", {}, None)
    waits = []
    with pytest.raises(HTTPError):
        poll(Provider(), Store(tmp_path / "db"), "bl1", 2024, cycles=2, sleep=waits.append)
    assert waits == []

def test_failed_cycle_recovers(tmp_path):
    class Provider:
        calls = 0
        def fetch(self, *args):
            self.calls += 1
            if self.calls <= 3:
                raise URLError("temporary")
            return [Fixture("demo", "1", "A", "B")]
    store = Store(tmp_path / "db")
    waits = []
    assert poll(Provider(), store, "bl1", 2024, cycles=2, sleep=waits.append) == 1
    assert waits == [2, 4, 60]
    assert len(store.fixtures()) == 1

def test_invalid_poll_arguments():
    with pytest.raises(SystemExit):
        cli.main(["bl1", "2024", "--poll", "30"])
