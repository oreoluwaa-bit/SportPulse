"""SQLite fixture store with transactional, change-only history."""
import sqlite3
from contextlib import closing, contextmanager
from datetime import datetime, timezone
from .models import Fixture

_COLUMNS = "source, external_id, home, away, home_score, away_score"


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


class Store:
    def __init__(self, path):
        self.path = path
        with self._connection(write=True) as db:
            db.execute("""CREATE TABLE IF NOT EXISTS fixtures (
                source TEXT, external_id TEXT, home TEXT, away TEXT,
                home_score INTEGER, away_score INTEGER,
                PRIMARY KEY(source, external_id))""")
            db.execute("""CREATE TABLE IF NOT EXISTS fixture_history (
                id INTEGER PRIMARY KEY, source TEXT NOT NULL, external_id TEXT NOT NULL,
                home TEXT NOT NULL, away TEXT NOT NULL, home_score INTEGER, away_score INTEGER,
                observed_at TEXT NOT NULL)""")
            db.execute("""CREATE INDEX IF NOT EXISTS fixture_history_lookup
                ON fixture_history(source, external_id, id)""")
            # Seed existing databases once per fixture, without inventing historical dates.
            db.execute(f"""INSERT INTO fixture_history ({_COLUMNS}, observed_at)
                SELECT source, external_id, home, away, home_score, away_score, ?
                FROM fixtures f WHERE NOT EXISTS (
                    SELECT 1 FROM fixture_history h
                    WHERE h.source=f.source AND h.external_id=f.external_id)""", (_now(),))

    @contextmanager
    def _connection(self, write=False):
        with closing(sqlite3.connect(self.path, timeout=15)) as db:
            with db:
                if write:
                    db.execute("BEGIN IMMEDIATE")
                yield db

    def save(self, fixture: Fixture):
        self.save_many([fixture])

    def save_many(self, fixtures):
        """Commit a complete snapshot atomically; return only changed fixtures."""
        unique = {}
        for fixture in fixtures:
            key = (fixture.source, fixture.external_id)
            if key in unique and unique[key] != fixture:
                raise ValueError("Conflicting records for one fixture in a snapshot")
            unique[key] = fixture
        changed = []
        with self._connection(write=True) as db:
            stamp = _now()
            for key, fixture in unique.items():
                previous = db.execute(f"SELECT {_COLUMNS} FROM fixtures WHERE source=? AND external_id=?", key).fetchone()
                values = (fixture.source, fixture.external_id, fixture.home, fixture.away, fixture.home_score, fixture.away_score)
                if previous == values:
                    continue
                db.execute(f"""INSERT INTO fixtures ({_COLUMNS}) VALUES (?, ?, ?, ?, ?, ?)
                    ON CONFLICT(source, external_id) DO UPDATE SET
                    home=excluded.home, away=excluded.away,
                    home_score=excluded.home_score, away_score=excluded.away_score""", values)
                db.execute(f"INSERT INTO fixture_history ({_COLUMNS}, observed_at) VALUES (?, ?, ?, ?, ?, ?, ?)", (*values, stamp))
                changed.append(fixture)
        return changed

    def fixtures(self):
        with self._connection() as db:
            return [Fixture(*row) for row in db.execute(f"SELECT {_COLUMNS} FROM fixtures ORDER BY source, external_id")]

    def history(self, source, external_id):
        """Return (UTC observation timestamp, Fixture) pairs in observation order."""
        with self._connection() as db:
            rows = db.execute(f"SELECT observed_at, {_COLUMNS} FROM fixture_history WHERE source=? AND external_id=? ORDER BY id", (source, external_id))
            return [(row[0], Fixture(*row[1:])) for row in rows]
