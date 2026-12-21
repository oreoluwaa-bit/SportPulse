from datetime import datetime
import sqlite3
import pytest
from sportpulse.models import Fixture
from sportpulse.storage import Store

def test_history_records_changes_and_survives_restart(tmp_path):
    path = tmp_path / "history.db"
    first = Fixture("demo", "1", "A", "B")
    second = Fixture("demo", "1", "A", "B", 2, 1)
    store = Store(path)
    assert store.save_many([first, first]) == [first]
    assert store.save_many([first]) == []
    assert store.save_many([second]) == [second]
    assert store.save_many([first]) == [first]
    reopened = Store(path)
    history = reopened.history("demo", "1")
    assert [f for _, f in history] == [first, second, first]
    assert all(datetime.fromisoformat(t).utcoffset().total_seconds() == 0 for t, _ in history)
    assert reopened.fixtures() == [first]

def test_existing_database_migration(tmp_path):
    path = tmp_path / "legacy.db"
    with sqlite3.connect(path) as db:
        db.execute("CREATE TABLE fixtures (source TEXT, external_id TEXT, home TEXT, away TEXT, home_score INTEGER, away_score INTEGER, PRIMARY KEY(source, external_id))")
        db.execute("INSERT INTO fixtures VALUES ('old', '1', 'A', 'B', 1, 0)")
    store = Store(path)
    assert len(store.history("old", "1")) == 1
    assert Store(path).history("old", "1") == store.history("old", "1")

def test_conflicting_snapshot_rejected_without_changes(tmp_path):
    store = Store(tmp_path / "data.db")
    with pytest.raises(ValueError):
        store.save_many([Fixture("a", "1", "A", "B"), Fixture("a", "1", "A", "B", 1, 0)])
    assert store.fixtures() == []

def test_batch_rolls_back_on_write_failure(tmp_path):
    path = tmp_path / "rollback.db"
    store = Store(path)
    with sqlite3.connect(path) as db:
        db.execute("""CREATE TRIGGER reject_history BEFORE INSERT ON fixture_history
            WHEN NEW.external_id = '2' BEGIN SELECT RAISE(ABORT, 'test failure'); END""")
    with pytest.raises(sqlite3.IntegrityError):
        store.save_many([Fixture("a", "1", "A", "B"), Fixture("a", "2", "C", "D")])
    assert store.fixtures() == []
    assert store.history("a", "1") == []
