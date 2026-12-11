"""Small JSON API for the fraud analyst console.

Run from the repo root: python3 -m api.server   (serves on http://127.0.0.1:8000)
"""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from analytics.rule_impact import rule_impact
from api import feedback
from api.sample_queue import QUEUE
from api.score import score

MAX_BODY = 4096


def review_queue() -> list[dict]:
    """Score every payment in the review queue, highest risk first."""
    rows = []
    for p in QUEUE:
        result = score(p)
        result.update(amount=p.amount, counterparty=p.counterparty, cross_border=p.cross_border)
        rows.append(result)
    return sorted(rows, key=lambda r: r["risk"], reverse=True)


ROUTES = {
    "/api/health": lambda: {"status": "ok"},
    "/api/queue": review_queue,
    "/api/feedback/summary": feedback.summary,
    "/api/rule-impact": rule_impact,
}

POST_ROUTES = {
    "/api/feedback": feedback.record,
}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        route = ROUTES.get(self.path.split("?")[0])
        if route is None:
            self._send(404, {"error": "not found"})
            return
        self._send(200, route())

    def do_POST(self):
        route = POST_ROUTES.get(self.path.split("?")[0])
        if route is None:
            self._send(404, {"error": "not found"})
            return
        length = int(self.headers.get("Content-Length", 0))
        if length > MAX_BODY:
            self._send(413, {"error": "request too large"})
            return
        try:
            body = json.loads(self.rfile.read(length) or b"{}")
            self._send(201, route(body))
        except (json.JSONDecodeError, feedback.FeedbackError) as err:
            self._send(400, {"error": str(err)})

    def _send(self, status: int, body) -> None:
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, fmt, *args):  # quieter console during demos
        pass


if __name__ == "__main__":
    print("Serving analyst API on http://127.0.0.1:8000")
    ThreadingHTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
