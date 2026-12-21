import pytest
from sportpulse.scraping import parse_fixtures, validate_url

HTML = '<div data-match-id="1" data-home-score="2" data-away-score="0"><span class="home">A</span><span class="away">B</span></div>'

def test_parse():
    pytest.importorskip('bs4')
    fixture, = parse_fixtures(HTML, 'demo')
    assert (fixture.home, fixture.away, fixture.home_score, fixture.away_score) == ('A', 'B', 2, 0)

def test_invalid_url():
    with pytest.raises(ValueError):
        validate_url('file:///etc/passwd')
