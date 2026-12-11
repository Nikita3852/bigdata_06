"""Сервис оценки: HTTP и метрики Prometheus в одном процессе и на одном порту."""

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from prometheus_client import Counter, Histogram, generate_latest

REQUESTS = Counter("score_requests_total", "HTTP запросы к /score", ["code"])
LATENCY = Histogram(
    "score_latency_seconds",
    "Время расчёта оценки",
    buckets=(0.001, 0.005, 0.01, 0.025, 0.05, 0.1, 0.2, 0.5, 1.0),
)


def score(hour, lag):
    return 0.4 + 0.02 * hour + 0.8 * lag


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, content_type="application/json"):
        payload = body if isinstance(body, bytes) else body.encode()
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        url = urlparse(self.path)
        if url.path == "/health":
            self._send(200, '{"status":"ok"}')
            return
        if url.path == "/metrics":
            self._send(200, generate_latest(), "text/plain; version=0.0.4; charset=utf-8")
            return
        if url.path != "/score":
            self._send(404, '{"error":"not found"}')
            return
        try:
            hour = float(parse_qs(url.query)["hour"][0])
            lag = float(parse_qs(url.query)["lag"][0])
            if not (0 <= hour < 24 and 0 <= lag <= 10):
                raise ValueError
        except (KeyError, ValueError):
            REQUESTS.labels(code="400").inc()
            self._send(400, '{"error":"нужны hour в [0;24) и lag в [0;10]"}')
            return
        with LATENCY.time():
            value = score(hour, lag)
        REQUESTS.labels(code="200").inc()
        self._send(200, json.dumps({"score": round(value, 4)}))

    def log_message(self, *args):
        pass


def make_server(host="127.0.0.1", port=0):
    return ThreadingHTTPServer((host, port), Handler)


if __name__ == "__main__":
    server = make_server("0.0.0.0", int(os.environ.get("PORT", "8000")))
    print("score_service:", server.server_address, "- /score /health /metrics", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.shutdown()
