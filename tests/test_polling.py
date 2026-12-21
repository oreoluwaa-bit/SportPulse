from urllib.error import URLError, HTTPError
import pytest
from sportpulse.polling import retry, poll
from sportpulse.models import Fixture
from sportpulse.storage import Store

def test_retry():
    calls = []
    waits = []
    def operation():
        calls.append(1)
        if len(calls) < 3:
            raise URLError("temporary")
        return 42
    assert retry(operation, sleep=waits.append) == 42
    assert waits == [2, 4]

def test_no_retry_on_rate_limit():
    waits = []
    def operation():
        raise HTTPError("https://example.com", 429, "rate limit", {}, None)
    with pytest.raises(HTTPError):
        retry(operation, sleep=waits.append)
    assert waits == []

def test_poll(tmp_path):
    class Provider:
        count = 0
        def fetch(self, league, season):
            self.count += 1
            return [Fixture("demo", "1", "A", "B", self.count, 0)]
    store = Store(tmp_path / "poll.db")
    waits = []
    poll(Provider(), store, "bl1", 2024, cycles=2, sleep=waits.append)
    assert store.fixtures()[0].home_score == 2
    assert waits == [60]
