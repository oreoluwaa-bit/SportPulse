from sportpulse.providers.openligadb import OpenLigaDB

def test_live_bundesliga():
    fixtures = OpenLigaDB().fetch('bl1', 2024)
    assert len(fixtures) > 0
    assert all(f.home and f.away for f in fixtures)
