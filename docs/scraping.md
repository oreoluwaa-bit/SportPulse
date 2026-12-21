# Browser automation

Install `pip install -r requirements-scraping.txt` and `python -m playwright install chromium`. Selenium requires Chrome and a compatible driver (Selenium Manager can provision one). The three clients return HTML; `parse_fixtures(html, source)` extracts rows matching the documented demo schema: data-match-id, .home, .away, optional data-home-score and data-away-score. Adapt selectors for each authorized provider. Do not bypass authentication, anti-bot protections or rate limits. Browser clients have not yet been integration-tested against a live provider.
