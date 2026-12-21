"""Refresh football scores and identify changed fixtures."""
import logging
from .storage import Store

def refresh_scores(provider, store: Store, league: str, season: int):
    previous = {(f.source, f.external_id): f for f in store.fixtures()}
    incoming = provider.fetch(league, season)
    changed = []
    for fixture in incoming:
        key = (fixture.source, fixture.external_id)
        old = previous.get(key)
        if old != fixture:
            store.save(fixture)
            changed.append(fixture)
    logging.getLogger(__name__).info("Refreshed %d fixtures; %d changed", len(incoming), len(changed))
    return changed
