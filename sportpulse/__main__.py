import argparse
import logging
from .config import Settings
from .logging_setup import configure_logging
from .storage import Store
from .providers.openligadb import OpenLigaDB

def main():
    parser = argparse.ArgumentParser(description='Import football fixtures from OpenLigaDB')
    parser.add_argument('league', help='League shortcut, e.g. bl1')
    parser.add_argument('season', type=int, help='Season start year')
    args = parser.parse_args()
    settings = Settings.from_env()
    configure_logging(settings)
    fixtures = OpenLigaDB().fetch(args.league, args.season)
    store = Store(settings.database)
    for fixture in fixtures:
        store.save(fixture)
    logging.info('Imported %d fixtures', len(fixtures))

if __name__ == '__main__':
    main()
