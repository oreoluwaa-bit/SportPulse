"""Normalize and compare supplied decimal odds for identical markets."""
from dataclasses import dataclass
from decimal import Decimal

@dataclass(frozen=True)
class Quote:
    event_id: str
    market: str
    outcome: str
    provider: str
    decimal_odds: Decimal

    def __post_init__(self):
        if not all(v.strip() for v in (self.event_id, self.market, self.outcome, self.provider)):
            raise ValueError("Quote identifiers are required")
        if not self.decimal_odds.is_finite() or self.decimal_odds <= 1:
            raise ValueError("Invalid decimal odds")

def compare_quotes(quotes):
    groups = {}
    for quote in quotes:
        key = (quote.event_id, quote.market, quote.outcome)
        groups.setdefault(key, []).append(quote)
    return {key: sorted(values, key=lambda q: q.provider) for key, values in groups.items()}
