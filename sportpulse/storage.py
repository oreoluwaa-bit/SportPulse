import sqlite3
from .models import Fixture

class Store:
    def __init__(self, path):
        self.path = path
        with sqlite3.connect(path) as db:
            db.execute('CREATE TABLE IF NOT EXISTS fixtures (source TEXT, external_id TEXT, home TEXT, away TEXT, home_score INTEGER, away_score INTEGER, PRIMARY KEY(source, external_id))')

    def save(self, fixture: Fixture):
        with sqlite3.connect(self.path) as db:
            db.execute('INSERT INTO fixtures VALUES (?, ?, ?, ?, ?, ?) ON CONFLICT(source, external_id) DO UPDATE SET home=excluded.home, away=excluded.away, home_score=excluded.home_score, away_score=excluded.away_score', (fixture.source, fixture.external_id, fixture.home, fixture.away, fixture.home_score, fixture.away_score))

    def fixtures(self):
        with sqlite3.connect(self.path) as db:
            return [Fixture(*row) for row in db.execute('SELECT * FROM fixtures ORDER BY source, external_id')]
