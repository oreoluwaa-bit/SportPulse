"""Bounded polling for authorized football data providers."""
import logging
import time
from urllib.error import HTTPError, URLError
from .monitor import refresh_scores

logger = logging.getLogger(__name__)

def retry(operation, attempts=3, delay=2, sleep=time.sleep):
    if attempts < 1 or delay < 0:
        raise ValueError("Invalid retry configuration")
    for index in range(attempts):
        try:
            return operation()
        except (URLError, TimeoutError) as exc:
            if isinstance(exc, HTTPError) and exc.code not in (500, 502, 503, 504):
                raise
            if index == attempts - 1:
                raise
            logger.warning("Transient provider failure; retrying")
            sleep(min(delay * 2 ** index, 60))

def poll(provider, store, league, season, interval=60, cycles=None, sleep=time.sleep):
    if interval < 60 or (cycles is not None and cycles < 1):
        raise ValueError("Use an interval of at least 60 seconds and positive cycles")
    count = 0
    while cycles is None or count < cycles:
        try:
            retry(lambda: refresh_scores(provider, store, league, season), sleep=sleep)
        except (URLError, TimeoutError):
            logger.exception("Provider refresh failed")
        count += 1
        if cycles is None or count < cycles:
            sleep(interval)
