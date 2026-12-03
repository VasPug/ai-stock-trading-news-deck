import json
import tempfile
import threading
import unittest
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from desk.fixtures import fixture_events
from desk.ledger import Desk
from desk.service import make_server


class ServiceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.desk = Desk(Path(self.tmp.name) / "db")
        self.desk.seed(fixture_events(datetime.now(timezone.utc)))
        self.server = make_server(
            self.desk,
            "test-secret",
            port=0,
            fixture_sessions=Path(self.tmp.name) / "sessions",
        )
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.url = f"http://127.0.0.1:{self.server.server_port}"

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()
        self.tmp.cleanup()

    def post(self, path, body, token="test-secret", session=None):
        headers = {
            "Authorization": "Bearer " + token,
            "Content-Type": "application/json",
        }
        if session:
            headers["X-Fixture-Session"] = session
        req = Request(self.url + path, data=json.dumps(body).encode(), headers=headers)
        return json.load(urlopen(req, timeout=5))

    def test_requires_bearer_auth(self):
        with self.assertRaises(HTTPError) as ctx:
            self.post("/article", {"event_id": "accepted"}, "wrong")
        self.assertEqual(ctx.exception.code, 401)

    def test_non_object_json_returns_bad_request(self):
        with self.assertRaises(HTTPError) as ctx:
            self.post("/article", [])
        self.assertEqual(ctx.exception.code, 400)

    def test_unpublished_market_revision_is_not_trusted(self):
        with self.assertRaises(HTTPError) as ctx:
            self.post(
                "/snapshot", {"event_id": "accepted", "ticker": "NVDA", "revision": 999}
            )
        self.assertEqual(ctx.exception.code, 409)

    def test_ingested_news_is_shared_across_conversations(self):
        event = fixture_events(datetime.now(timezone.utc))[0]
        event.update(
            id="live-example",
            desk_id="live-demo",
            source="bbc-technology",
            news_mode="live",
        )
        self.desk.ingest(event)
        for session in ["worker-first", "worker-retry"]:
            row = self.post("/article", {"event_id": "live-example"}, session=session)[
                "rows"
            ][0]
            self.assertEqual(row["news_mode"], "live")

    def test_read_and_order_receipt(self):
        self.assertEqual(
            self.post("/article", {"event_id": "accepted"})["rows"][0]["news_mode"],
            "mocked",
        )
        result = self.post(
            "/order",
            dict(
                event_id="accepted",
                ticker="NVDA",
                sentiment="favorable",
                evidence="NVIDIA reported revenue growth of 30 percent.",
                event_type="earnings",
                program_version="1.0.0",
            ),
        )
        self.assertEqual(result["rows"][0]["outcome"], "simulated_order_accepted")

    def test_dependency_failure_has_no_success_rows(self):
        result = self.post("/snapshot", {"event_id": "timeout", "ticker": "NVDA"})
        self.assertEqual(result["rows"][0]["dependency_ok"], False)
        self.assertEqual(result["rows"][0]["dependency_error"], "market timeout")

    def test_platform_conversations_have_isolated_cash(self):
        body = dict(
            event_id="accepted",
            ticker="NVDA",
            sentiment="favorable",
            evidence="NVIDIA reported revenue growth of 30 percent.",
            event_type="earnings",
            program_version="1.0.0",
        )
        a = self.post("/order", body, session="conversation-a")["rows"][0]
        b = self.post("/order", body, session="conversation-b")["rows"][0]
        self.assertNotEqual(a["receipt_id"], b["receipt_id"])
        self.assertEqual(
            a, self.post("/order", body, session="conversation-a")["rows"][0]
        )
        self.assertEqual(self.desk.account("accepted")["reserved_cents"], 0)
