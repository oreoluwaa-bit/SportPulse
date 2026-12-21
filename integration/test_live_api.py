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
