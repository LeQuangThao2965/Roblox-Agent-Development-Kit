"""Standalone loopback HTTP fallback for the RADK Viewer."""

from __future__ import annotations

import argparse
import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from .evidence_index import list_evidence, load_safe_blob
from .mcp_server import UI_HTML_PATH


class _Handler(BaseHTTPRequestHandler):
    def log_message(self, format: str, *args: object) -> None:  # noqa: A002
        return

    def _send_json(self, code: int, payload: dict) -> None:
        raw = json.dumps(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self) -> None:  # noqa: N802
        port = self.server.server_address[1]
        if self.headers.get("Host") not in {f"127.0.0.1:{port}", f"localhost:{port}"}:
            self._send_json(403, {"ok": False, "error": "Use the local Viewer URL"})
            return
        parsed = urlparse(self.path)
        if parsed.path in ("/", "/index.html"):
            html = UI_HTML_PATH.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(html)))
            self.send_header(
                "Content-Security-Policy",
                "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; "
                "img-src data: blob:; connect-src 'self' data: blob:; frame-ancestors 'none'",
            )
            self.end_headers()
            self.wfile.write(html)
            return

        if parsed.path == "/api/evidence":
            idx = list_evidence()
            self._send_json(200, {
                "mode": "overview",
                "assets": idx["assets"],
                "playtests": idx["playtests"],
                "selectedAsset": idx["assets"][-1] if idx["assets"] else None,
                "selectedPlaytest": idx["playtests"][-1] if idx["playtests"] else None,
            })
            return

        if parsed.path == "/api/blob":
            qs = parse_qs(parsed.query)
            p = (qs.get("path") or [""])[0]
            try:
                self._send_json(200, load_safe_blob(p))
            except (OSError, ValueError):
                self._send_json(400, {"ok": False, "error": "Evidence media unavailable"})
            return

        self.send_error(404)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="RADK Viewer Web Fallback Server")
    parser.add_argument("--host", choices=["127.0.0.1", "localhost"], default="127.0.0.1")
    parser.add_argument("--port", type=int, default=18765)
    args = parser.parse_args(argv)
    srv = ThreadingHTTPServer((args.host, args.port), _Handler)
    print(f"RADK Viewer listening on http://{args.host}:{srv.server_address[1]}/", flush=True)
    srv.serve_forever()
    return 0


if __name__ == "__main__":
    sys.exit(main())
