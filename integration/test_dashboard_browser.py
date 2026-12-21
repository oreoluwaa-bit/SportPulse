"""Exercise the real dashboard in a Chromium browser against a temporary database."""
import socket
import threading
import time
from pathlib import Path
import pytest
import uvicorn
from playwright.sync_api import sync_playwright, expect
from sportpulse.dashboard import create_app
from sportpulse.models import Fixture
from sportpulse.storage import Store

@pytest.fixture
def dashboard_url(tmp_path):
    path = tmp_path / "browser.db"
    store = Store(path)
    store.save(Fixture("demo", "one", "North FC", "South FC"))
    store.save(Fixture("demo", "one", "North FC", "South FC", 2, 1))
    store.save(Fixture("other", "two", "East FC", "West FC"))
    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    sock.listen()
    port = sock.getsockname()[1]
    server = uvicorn.Server(uvicorn.Config(create_app(path), log_level="error"))
    thread = threading.Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
    thread.start()
    try:
        deadline = time.monotonic() + 10
        while not server.started and thread.is_alive() and time.monotonic() < deadline:
            time.sleep(0.05)
        assert server.started, "Dashboard did not start"
        yield f"http://127.0.0.1:{port}"
    finally:
        server.should_exit = True
        thread.join(timeout=10)
        sock.close()

def test_dashboard_in_browser(dashboard_url):
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        try:
            page = browser.new_page(accept_downloads=True)
            page.goto(dashboard_url)
            expect(page.locator("#total")).to_have_text("2")
            page.locator("#source").select_option("demo")
            page.get_by_role("button", name="Apply filters").click()
            expect(page.locator("#total")).to_have_text("1")
            expect(page.locator("#rows")).to_contain_text("North FC")
            page.get_by_role("button", name="View history").click()
            expect(page.locator("#history-status")).to_have_text("2 recorded change(s)")
            with page.expect_download() as download_info:
                page.locator("#csv").click()
            text = Path(download_info.value.path()).read_text()
            assert "North FC" in text and "East FC" not in text
            page.get_by_role("button", name="Close").click()
            expect(page.locator("#history")).to_be_hidden()
        finally:
            browser.close()
