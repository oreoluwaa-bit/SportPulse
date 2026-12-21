from sportpulse.providers.openfootball import OpenFootball
from sportpulse.providers.football_data import FootballData

def test_openfootball():
    data = {'matches': [{'round': '1', 'team1': 'A', 'team2': 'B', 'score': {'ft': [2, 1]}}]}
    fixture, = OpenFootball.parse(data, 'en1', 2024)
    assert fixture.home_score == 2

def test_football_data():
    data = {'matches': [{'id': 1, 'homeTeam': {'name': 'A'}, 'awayTeam': {'name': 'B'}, 'score': {'fullTime': {'home': None, 'away': None}}}]}
    fixture, = FootballData.parse(data)
    assert fixture.home_score is None
