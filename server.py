"""Runs Aangan on your laptop and talks to Sarvam, keeping your API key private."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from api._sarvam import handle_api_post, send_reply

HERE = Path(__file__).parent
PORT = 8000
ROUTES = {"/api/recap", "/api/name", "/api/speak", "/api/letter"}


class Handler(BaseHTTPRequestHandler):
    def local(self):
        return self.headers.get("Host", "").split(":")[0] in ("localhost", "127.0.0.1")

    def do_GET(self):
        # Only the page is served, so .env can never be downloaded.
        if self.local() and self.path.split("?")[0] in ("/", "/index.html"):
            send_reply(self, 200, (HERE / "index.html").read_bytes(), "text/html; charset=utf-8")
        else:
            send_reply(self, 404, {"error": "Not found"})

    def do_POST(self):
        path = self.path.split("?")[0]
        if not (self.local() and path in ROUTES):
            return send_reply(self, 404, {"error": "Not found"})
        handle_api_post(self, path)


if __name__ == "__main__":
    print(f"Aangan is running: open http://localhost:{PORT}")
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
