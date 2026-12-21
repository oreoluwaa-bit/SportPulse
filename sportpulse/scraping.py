"""Extract fixture rows from authorized HTML sources using interchangeable clients."""
from urllib.parse import urlsplit
from .models import Fixture

def validate_url(url):
    parsed = urlsplit(url)
    if parsed.scheme not in ('http', 'https') or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError('Expected HTTP(S) URL without credentials')
    return url

def parse_fixtures(html, source):
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(html, 'html.parser')
    def score(row, key):
        value = row.get(key, '').strip()
        return int(value) if value else None
    return [Fixture(source, row['data-match-id'], row.select_one('.home').get_text(strip=True), row.select_one('.away').get_text(strip=True), score(row, 'data-home-score'), score(row, 'data-away-score')) for row in soup.select('[data-match-id]')]

def fetch_requests(url):
    import requests
    response = requests.get(validate_url(url), timeout=20, headers={'User-Agent': 'SportPulse/0.1'})
    response.raise_for_status()
    return response.text

def fetch_selenium(url, selector='[data-match-id]'):
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    options = webdriver.ChromeOptions()
    options.add_argument('--headless=new')
    driver = webdriver.Chrome(options=options)
    try:
        driver.set_page_load_timeout(20)
        driver.get(validate_url(url))
        WebDriverWait(driver, 20).until(EC.presence_of_element_located((By.CSS_SELECTOR, selector)))
        return driver.page_source
    finally:
        driver.quit()

def fetch_playwright(url, selector='[data-match-id]'):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        try:
            page = browser.new_page()
            page.goto(validate_url(url), timeout=20000)
            page.locator(selector).first.wait_for(timeout=20000)
            return page.content()
        finally:
            browser.close()
