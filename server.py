# server.py
# Serves the BreakdownRadar page. Standard library only, nothing to install.
# Run it:  python3 server.py   then open http://127.0.0.1:8000

import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import radar
from km_wachter import SERVICE_INTERVAL_KM, WARN_AT_PERCENT

HERE = Path(__file__).parent


def build_payload() -> dict:
    """Score the fleet with the real code and package it for the page."""
    weights, scored = radar.run()
    return {
        "cars": scored,
        "weights": {c: round(w, 3) for c, w in weights.items() if w},
        "backtest": radar.backtest(scored),
        "rule": {"interval_km": SERVICE_INTERVAL_KM, "warn_at_percent": WARN_AT_PERCENT},
    }


class Handler(BaseHTTPRequestHandler):
    """Two routes: the page at / and the data at /api/radar."""

    def do_GET(self) -> None:
        if self.path in ("/", "/index.html"):
            self._send(200, "text/html; charset=utf-8", (HERE / "index.html").read_bytes())
        elif self.path == "/api/radar":
            body = json.dumps(build_payload()).encode()
            self._send(200, "application/json", body)
        else:
            self._send(404, "text/plain", b"not found")

    def _send(self, status: int, content_type: str, body: bytes) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args) -> None:
        """Keep the terminal quiet."""


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    print(f"BreakdownRadar running at http://127.0.0.1:{port}  (Ctrl+C to stop)")
    HTTPServer(("127.0.0.1", port), Handler).serve_forever()
