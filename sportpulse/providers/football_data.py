import json
import os
import re
from urllib.request import Request, urlopen
from sportpulse.models import Fixture

class FootballData:
    def __init__(self, token=None):
        self.token = token or os.getenv('FOOTBALL_DATA_TOKEN')
        if not self.token:
            raise ValueError('Set FOOTBALL_DATA_TOKEN')

    def fetch(self, league, season):
        if not re.fullmatch(r'[A-Z0-9]+', league) or type(season) is not int or not 1900 <= season <= 2100:
            raise ValueError('Invalid competition or season')
        request = Request(f'https://api.football-data.org/v4/competitions/{league}/matches?season={season}', headers={'X-Auth-Token': self.token})
        with urlopen(request, timeout=20) as response:
            return self.parse(json.load(response))

    @staticmethod
    def parse(data):
        fixtures = []
        for match in data['matches']:
            score = match.get('score', {}).get('fullTime') or {}
            fixtures.append(Fixture('football-data', str(match['id']), match['homeTeam']['name'], match['awayTeam']['name'], score.get('home'), score.get('away')))
        return fixtures
