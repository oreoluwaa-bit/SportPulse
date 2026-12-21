from decimal import Decimal
import pytest
from sportpulse.odds import Quote, compare_quotes

def test_grouping():
    a = Quote('1', 'full-time', 'home', 'A', Decimal('2.1'))
    b = Quote('1', 'full-time', 'home', 'B', Decimal('2.2'))
    c = Quote('1', 'half-time', 'home', 'A', Decimal('2.0'))
    assert compare_quotes([b, a, c]) == {('1', 'full-time', 'home'): [a, b], ('1', 'half-time', 'home'): [c]}

def test_invalid():
    with pytest.raises(ValueError):
        Quote('1', 'full-time', 'home', 'A', Decimal('NaN'))
