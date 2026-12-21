import pytest
from sportpulse.models import Fixture
from sportpulse.storage import Store

def test_upsert(tmp_path):
    store = Store(tmp_path / 'test.db')
    store.save(Fixture('demo', '1', 'A', 'B'))
    updated = Fixture('demo', '1', 'A', 'B', 2, 1)
    store.save(updated)
    assert store.fixtures() == [updated]

def test_invalid_score():
    with pytest.raises(ValueError):
        Fixture('demo', '1', 'A', 'B', -1, 0)
