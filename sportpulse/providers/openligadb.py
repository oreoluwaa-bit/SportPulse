"""OpenLigaDB public football API adapter."""
import json
import re
from urllib.request import urlopen, Request
from sportpulse.models import Fixture

class OpenLigaDB:
    base_url = 'https://api.openligadb.de/getmatchdata'

    def __init__(self, opener=urlopen):
        self.opener = opener

    def fetch(self, league: str, season: int):
        if not re.fullmatch(r'[a-zA-Z0-9_-]+', league) or type(season) is not int or not 1900 <= season <= 2100:
            raise ValueError('Invalid league or season')
        request = Request(f'{self.base_url}/{league}/{season}', headers={'Accept': 'application/json', 'User-Agent': 'SportPulse/0.1'})
        with self.opener(request, timeout=20) as response:
            data = json.load(response)
        return self.parse(data)

    @staticmethod
    def parse(data):
        if not isinstance(data, list):
            raise ValueError('Expected match list')
        fixtures = []
        for match in data:
            final = next((r for r in match.get('matchResults', []) if r.get('resultTypeID') == 2), {})
            fixtures.append(Fixture('openligadb', str(match['matchID']), match['team1']['teamName'], match['team2']['teamName'], final.get('pointsTeam1'), final.get('pointsTeam2')))
        return fixtures
