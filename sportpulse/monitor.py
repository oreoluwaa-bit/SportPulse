"""Refresh football scores and identify changed fixtures."""
import logging
from .storage import Store

def refresh_scores(provider, store: Store, league: str, season: int):
    incoming = list(provider.fetch(league, season))
    changed = store.save_many(incoming)
    logging.getLogger(__name__).info("Refreshed %d fixtures; %d changed", len(incoming), len(changed))
    return changed
