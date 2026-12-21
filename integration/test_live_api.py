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

import os
import pytest
from sportpulse.providers.football_data import FootballData

@pytest.mark.skipif(not os.getenv('FOOTBALL_DATA_TOKEN'), reason='API token unavailable')
def test_football_data_live():
    fixtures = FootballData().fetch('PL', 2026)
    assert fixtures
    assert all(f.home and f.away for f in fixtures)
