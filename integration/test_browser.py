from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
import pytest
from sportpulse.scraping import fetch_requests, fetch_selenium, fetch_playwright, parse_fixtures

HTML = b'<html><body><div data-match-id="1" data-home-score="2" data-away-score="1"><span class="home">A</span><span class="away">B</span></div></body></html>'

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-Type', 'text/html')
        self.end_headers()
        self.wfile.write(HTML)

@pytest.fixture(scope='module')
def url():
    server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f'http://127.0.0.1:{server.server_port}/'
    finally:
        server.shutdown()
        server.server_close()
        thread.join()

@pytest.mark.parametrize('fetch', [fetch_requests, fetch_selenium, fetch_playwright])
def test_real_client(fetch, url):
    fixture, = parse_fixtures(fetch(url), 'integration')
    assert (fixture.home, fixture.away, fixture.home_score) == ('A', 'B', 2)
