"""Bounded polling for authorized football data providers."""
import logging
import time
from urllib.error import HTTPError, URLError
from .monitor import refresh_scores

logger = logging.getLogger(__name__)
_TRANSIENT = {500, 502, 503, 504}

def retry(operation, attempts=3, delay=2, sleep=time.sleep):
    if type(attempts) is not int or attempts < 1 or delay < 0:
        raise ValueError("Invalid retry configuration")
    for index in range(attempts):
        try:
            return operation()
        except (URLError, TimeoutError) as exc:
            if isinstance(exc, HTTPError) and exc.code not in _TRANSIENT:
                raise
            if index == attempts - 1:
                raise
            logger.warning("Transient provider failure; retrying")
            sleep(min(delay * 2 ** index, 60))

def poll(provider, store, league, season, interval=60, cycles=None, sleep=time.sleep):
    """Return the number of failed refresh cycles; stop on permanent HTTP errors."""
    if type(interval) is not int or interval < 60 or (cycles is not None and (type(cycles) is not int or cycles < 1)):
        raise ValueError("Use an interval of at least 60 seconds and positive cycles")
    count = failures = 0
    while cycles is None or count < cycles:
        try:
            retry(lambda: refresh_scores(provider, store, league, season), sleep=sleep)
        except HTTPError as exc:
            if exc.code not in _TRANSIENT:
                # Stop on authorization errors and rate limits; operator can adjust limits.
                raise
            failures += 1
            logger.warning("Provider refresh failed (HTTP %s)", exc.code)
        except (URLError, TimeoutError):
            failures += 1
            logger.warning("Provider refresh failed after retries")
        count += 1
        if cycles is None or count < cycles:
            sleep(interval)
    return failures
