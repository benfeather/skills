"""Serves the pages: `python3 -m club`, then http://localhost:8000."""

from http.server import BaseHTTPRequestHandler, HTTPServer

from club.pages import render


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        try:
            page = render(self.path)
        except KeyError:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(page.encode())


if __name__ == "__main__":
    HTTPServer(("localhost", 8000), Handler).serve_forever()
