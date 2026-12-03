"""Bearer-authenticated HTTP adapter for Apollo. Only fictional records are served."""

import hashlib
import hmac
import json
import os
import threading
import time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .fixtures import fixture_events
from .ledger import Desk, GuardError


def make_server(
    desk: Desk, token: str, port: int = 8765, fixture_sessions=None
) -> ThreadingHTTPServer:
    """Bind loopback; callers must authenticate even through a temporary HTTPS tunnel."""
    if not token:
        raise ValueError("DESK_TOKEN must be configured")
    sessions = {}
    session_lock = threading.Lock()
    fixture_ids = {event["id"] for event in fixture_events(datetime.now(timezone.utc))}

    def session_desk(key, event_id):
        # Synthetic cases isolate portfolio mutations per conversation. Ingested
        # live/archive events always use the shared desk and its durable receipts.
        if not key or fixture_sessions is None or event_id not in fixture_ids:
            return desk
        digest = hashlib.sha256(key.encode()).hexdigest()
        with session_lock:
            if digest not in sessions:
                path = Path(fixture_sessions) / (digest + ".sqlite")
                exists = path.exists()
                sessions[digest] = Desk(path)
                if not exists:
                    sessions[digest].seed(fixture_events(datetime.now(timezone.utc)))
            return sessions[digest]

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_args):
            pass  # Never log authorization headers or raw article bodies.

        def respond(self, status, payload):
            data = json.dumps(payload).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_POST(self):
            start = time.monotonic()
            status = 500
            event_id = None
            try:
                if not hmac.compare_digest(
                    self.headers.get("Authorization", ""), "Bearer " + token
                ):
                    status = 401
                    self.respond(status, {"error": "unauthorized"})
                    return
                length = int(self.headers.get("Content-Length", "0"))
                if not 0 < length <= 1048576:
                    status = 413
                    self.respond(status, {"error": "body_size"})
                    return
                body = json.loads(self.rfile.read(length))
                if not isinstance(body, dict) or not isinstance(
                    body.get("event_id"), str
                ):
                    raise ValueError("Expected an object with an event ID")
                event_id = body.get("event_id")
                active = session_desk(self.headers.get("X-Fixture-Session"), event_id)
                if self.path == "/article":
                    result = active.article(body["event_id"])
                elif self.path == "/snapshot":
                    try:
                        result = dict(
                            active.snapshot(body["event_id"], body["ticker"]),
                            dependency_ok=True,
                            dependency_error="none",
                        )
                        if (
                            "revision" in body
                            and body["revision"] != result["market_revision"]
                        ):
                            raise GuardError(
                                "Requested market revision is not current; refresh trusted host context"
                            )
                    except TimeoutError:
                        result = dict(
                            dependency_ok=False, dependency_error="market timeout"
                        )
                elif self.path == "/order":
                    result = active.submit_order(body)
                elif self.path == "/review":
                    result = active.record(body, review=True)
                elif self.path == "/decision":
                    result = active.record(body)
                else:
                    status = 404
                    self.respond(status, {"error": "not_found"})
                    return
                status = 200
                self.respond(status, {"rows": [result]})
            except GuardError as exc:
                status = 409
                self.respond(status, {"error": str(exc)})
            except (KeyError, ValueError, TypeError):
                status = 400
                self.respond(status, {"error": "invalid_request"})
            except TimeoutError:
                status = 503
                self.respond(status, {"error": "dependency_timeout"})
            finally:
                print(
                    json.dumps(
                        dict(
                            kind="desk_http",
                            path=self.path,
                            event_id=event_id,
                            status=status,
                            elapsed_ms=round((time.monotonic() - start) * 1000, 2),
                        )
                    ),
                    flush=True,
                )

    return ThreadingHTTPServer(("127.0.0.1", port), Handler)


if __name__ == "__main__":
    server = make_server(
        Desk(os.getenv("DESK_DB", ".runtime/desk.sqlite")),
        os.environ["DESK_TOKEN"],
        int(os.getenv("DESK_PORT", "8765")),
        fixture_sessions=os.getenv("DESK_FIXTURE_SESSIONS"),
    )
    print(
        "Fictional desk listening on loopback; bearer authentication required.",
        flush=True,
    )
    server.serve_forever()
