"""Loopback-only static test server with capacity for parallel browser asset bursts."""
from functools import partial
from gzip import compress
from io import BytesIO
from urllib.parse import urlsplit
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


class BrowserTestServer(ThreadingHTTPServer):
    # The default five pending connections can refuse simultaneous chunk/font
    # requests from three Chromium workers, leaving pages without hydration.
    request_queue_size = 128
    daemon_threads = True


class StaticHandler(SimpleHTTPRequestHandler):
    """Serve the built index with HTTP compression while retaining the raw fallback."""
    compressed_index = None

    def send_head(self):
        encodings = self.headers.get('Accept-Encoding', '').lower().split(',')
        if (urlsplit(self.path).path == '/data/variants-index.json'
                and 'gzip' in {value.strip() for value in encodings}
                and self.compressed_index is not None):
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Content-Encoding', 'gzip')
            self.send_header('Vary', 'Accept-Encoding')
            self.send_header('Content-Length', str(len(self.compressed_index)))
            self.end_headers()
            return BytesIO(self.compressed_index)
        return super().send_head()


if __name__ == '__main__':
    directory = Path(__file__).resolve().parents[1] / 'out'
    index = directory / 'data' / 'variants-index.json'
    if index.exists():
        StaticHandler.compressed_index = compress(index.read_bytes(), compresslevel=1)
    handler = partial(StaticHandler, directory=str(directory))
    with BrowserTestServer(('127.0.0.1', 4173), handler) as server:
        server.serve_forever()
