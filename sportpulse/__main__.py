"""Import or periodically refresh football fixtures."""
import argparse
import logging
from urllib.error import URLError
from .config import Settings
from .logging_setup import configure_logging
from .storage import Store
from .monitor import refresh_scores
from .polling import poll, retry
from .providers.openligadb import OpenLigaDB
from .providers.openfootball import OpenFootball
from .providers.football_data import FootballData

def main(argv=None):
    parser = argparse.ArgumentParser(description="Import football fixtures or run a recurring worker")
    parser.add_argument("league", help="Provider competition code, e.g. bl1, en.1 or PL")
    parser.add_argument("season", type=int, help="Season start year")
    parser.add_argument("--provider", choices=("openligadb", "openfootball", "football-data"), default="openligadb")
    parser.add_argument("--poll", type=int, metavar="SECONDS", help="Refresh repeatedly (minimum 60 seconds)")
    parser.add_argument("--cycles", type=int, help="Limit polling to N refresh attempts")
    args = parser.parse_args(argv)
    if args.poll is not None and args.poll < 60:
        parser.error("--poll must be at least 60 seconds")
    if args.cycles is not None and (args.poll is None or args.cycles < 1):
        parser.error("--cycles requires --poll and a positive value")
    providers = {"openligadb": OpenLigaDB, "openfootball": OpenFootball, "football-data": FootballData}
    try:
        settings = Settings.from_env()
        configure_logging(settings)
        provider = providers[args.provider]()
        store = Store(settings.database)
        if args.poll is None:
            retry(lambda: refresh_scores(provider, store, args.league, args.season))
        else:
            return int(bool(poll(provider, store, args.league, args.season, args.poll, args.cycles)))
    except KeyboardInterrupt:
        logging.info("Worker stopped")
        return 0
    except (URLError, TimeoutError, ValueError, KeyError, TypeError) as exc:
        # Avoid logging request credentials or external response payloads.
        logging.error("Import failed: %s", type(exc).__name__)
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
