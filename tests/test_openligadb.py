import io
import json
import pytest
from sportpulse.providers.openligadb import OpenLigaDB

MATCH = {'matchID': 42, 'team1': {'teamName': 'A'}, 'team2': {'teamName': 'B'}, 'matchResults': [{'resultTypeID': 1, 'pointsTeam1': 0, 'pointsTeam2': 0}, {'resultTypeID': 2, 'pointsTeam1': 2, 'pointsTeam2': 1}]}

def test_fetch():
    def opener(request, timeout):
        assert request.full_url.endswith('/bl1/2025')
        assert timeout == 20
        return io.BytesIO(json.dumps([MATCH]).encode())
    result = OpenLigaDB(opener).fetch('bl1', 2025)
    assert result[0].external_id == '42'
    assert result[0].home_score == 2

def test_unplayed():
    result = OpenLigaDB.parse([{**MATCH, 'matchResults': []}])
    assert result[0].home_score is None

def test_invalid_league():
    with pytest.raises(ValueError):
        OpenLigaDB().fetch('../bad', 2025)
