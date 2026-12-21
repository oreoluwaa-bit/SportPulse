from sportpulse.models import Fixture
from sportpulse.storage import Store
from sportpulse.monitor import refresh_scores

def test_refresh(tmp_path):
    store = Store(tmp_path / 'scores.db')
    class Provider:
        def fetch(self, league, season):
            return [Fixture('demo', '1', 'A', 'B', 1, 0)]
    provider = Provider()
    assert len(refresh_scores(provider, store, 'bl1', 2024)) == 1
    assert refresh_scores(provider, store, 'bl1', 2024) == []
    assert store.fixtures()[0].home_score == 1
