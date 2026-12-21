# Score monitoring and odds data
The refresh_scores function retrieves a provider snapshot, compares it with SQLite records and persists changed fixtures. It is a single refresh, not a continuous scheduler. OpenLigaDB coverage and update latency vary; its current adapter extracts final-result records, not guaranteed in-play scores.

The odds module groups supplied decimal quotes by canonical event, market and outcome. It does not retrieve live odds, recommend wagers or resolve event identifiers across providers. Tests use synthetic quotes. An authorized odds feed and timestamp/freshness handling are still required for production use.
