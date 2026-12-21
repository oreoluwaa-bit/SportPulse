import json
import re
from urllib.request import urlopen
from sportpulse.models import Fixture

class OpenFootball:
    def fetch(self, league, season):
        if not re.fullmatch(r'[a-z]{2}\.?[1-9]', league) or type(season) is not int or not 1900 <= season <= 2099:
            raise ValueError('Invalid league or season')
        league = league if '.' in league else league[:2] + '.' + league[2:]
        url = f'https://raw.githubusercontent.com/openfootball/football.json/master/{season}-{str(season+1)[-2:]}/{league}.json'
        with urlopen(url, timeout=20) as response:
            return self.parse(json.load(response), league, season)

    @staticmethod
    def parse(data, league, season):
        fixtures = []
        for match in data['matches']:
            scores = match.get('score', {}).get('ft') or [None, None]
            key = ':'.join(map(str, (league, season, match['round'], match['team1'], match['team2'])))
            fixtures.append(Fixture('openfootball', key, match['team1'], match['team2'], *scores))
        return fixtures
