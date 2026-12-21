# Scheduling and durable score history

Install with `pip install -e .`. Run a one-time import:

```sh
python -m sportpulse bl1 2026
```

Run the foreground worker (every 300 seconds, measured after each completed refresh):

```sh
python -m sportpulse bl1 2026 --poll 300
python -m sportpulse en.1 2024 --provider openfootball
python -m sportpulse PL 2026 --provider football-data --poll 300 --cycles 2
```

Football-Data.org uses FOOTBALL_DATA_TOKEN from the environment; never commit it.
Use SPORTPULSE_DATABASE to choose a persistent SQLite path. The default is sportpulse.db.
A cron or systemd service can invoke the one-shot command or supervise the foreground
worker. Use one worker per provider/competition/season to avoid overlapping stale
snapshots, and choose intervals that comply with provider terms. Ctrl+C stops the worker.
No hosted background worker or cron service is provisioned by these commands.

Transient failures receive up to three total attempts with exponential backoff.
Permanent HTTP errors including 429 stop the worker; inspect provider quota and wait
before restarting. Finite runs report a nonzero exit code if any cycle exhausted retries.

Database updates are atomic and provider-specific fixture identifiers are unique.
A history entry is written on each changed record, including corrections and null scores,
with the UTC observation timestamp. Existing SQLite data is seeded as a baseline at
migration time; these timestamps are not historical match times. Read history via
`Store(path).history(source, external_id)`. Repeated unchanged scores are not duplicated.
Provider delays apply; polling is not proof of real-time in-play coverage.
