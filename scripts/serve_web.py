"""Loopback-only static test server with capacity for parallel browser asset bursts."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


class BrowserTestServer(ThreadingHTTPServer):
    # The default five pending connections can refuse simultaneous chunk/font
    # requests from three Chromium workers, leaving pages without hydration.
    request_queue_size = 128
    daemon_threads = True


if __name__ == '__main__':
    directory = Path(__file__).resolve().parents[1] / 'out'
    handler = partial(SimpleHTTPRequestHandler, directory=str(directory))
    with BrowserTestServer(('127.0.0.1', 4173), handler) as server:
        server.serve_forever()
