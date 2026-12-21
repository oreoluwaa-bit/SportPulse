# Sports API integration

OpenLigaDB provides public football fixture data without an API key. Provider availability and coverage vary. Import a Bundesliga season with `python -m sportpulse bl1 2025` after `pip install -e .`. Set SPORTPULSE_DATABASE to choose the SQLite file. The adapter uses a 20-second timeout and maps final-result records into the shared fixture model. Tests use simulated HTTP responses; they do not prove live provider availability. Consult provider terms before recurring collection. Live polling and retries are future work.
