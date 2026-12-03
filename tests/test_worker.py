import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from desk.ledger import Desk
from desk.worker import Outbox, parse_feed, run_once

RSS = b"""<rss><channel><item><guid>story-1</guid><title>Microsoft announces product</title><link>https://www.bbc.com/news/a</link><description>New product details.</description><pubDate>Wed, 02 Dec 2026 19:00:00 GMT</pubDate></item></channel></rss>"""


class Response(io.BytesIO):
    def __init__(self, body, status=200):
        super().__init__(body)
        self.status = status


class WorkerTests(unittest.TestCase):
    def test_events_api_acknowledgement_is_not_a_completed_decision(self):
        with tempfile.TemporaryDirectory() as tmp:
            desk = Desk(Path(tmp) / "desk.sqlite")
            out = Outbox(Path(tmp) / "out.sqlite")
            with patch(
                "desk.worker.urlopen",
                side_effect=[Response(RSS), Response(b'{"event_id":"queued-1"}', 202)],
            ) as send:
                result = run_once(desk, out, key="test-key")
            event_id = parse_feed(RSS)[0]["id"]
            self.assertEqual(result["queued"], 1)
            self.assertEqual(result["completed_decisions"], 0)
            self.assertEqual(out.get(event_id)["status"], "queued")
            request = send.call_args.args[0]
            payload = json.loads(request.data)
            self.assertEqual(payload["agent_variables"]["event.id"], event_id)
            self.assertEqual(payload["agent_variables"]["event.market_revision"], 0)
            self.assertEqual(
                dict(request.header_items())["X-agent-api-key"], "test-key"
            )

    def test_events_api_rejects_a_missing_queue_acknowledgement(self):
        with tempfile.TemporaryDirectory() as tmp:
            desk = Desk(Path(tmp) / "desk.sqlite")
            out = Outbox(Path(tmp) / "out.sqlite")
            with patch(
                "desk.worker.urlopen", side_effect=[Response(RSS), Response(b"{}", 202)]
            ):
                result = run_once(desk, out, key="test-key")
            self.assertEqual(result["queued"], 0)
            self.assertEqual(result["delivery_failures"], 1)
            self.assertEqual(len(out.pending()), 1)

    def test_lost_events_response_after_commit_is_reconciled_in_same_poll(self):
        with tempfile.TemporaryDirectory() as tmp:
            desk = Desk(Path(tmp) / "desk.sqlite")
            out = Outbox(Path(tmp) / "out.sqlite")
            event = parse_feed(RSS)[0]

            def send(request, **kwargs):
                if request.data is None:
                    return Response(RSS)
                desk.record(
                    dict(
                        event_id=event["id"],
                        ticker="MSFT",
                        outcome="blocked_dependency",
                        program_version="1.0.0",
                    )
                )
                raise TimeoutError("Response lost after commit")

            with patch("desk.worker.urlopen", side_effect=send):
                result = run_once(desk, out, key="test-key")
            self.assertEqual(result["delivery_failures"], 1)
            self.assertEqual(result["completed_decisions"], 1)
            self.assertEqual(out.get(event["id"])["status"], "completed")

    def test_unfinished_ack_is_retried_then_exhausted(self):
        from desk.ledger import Desk
        from desk.worker import reconcile

        with tempfile.TemporaryDirectory() as tmp:
            now = [1000]
            out = Outbox(Path(tmp) / "out.sqlite", clock=lambda: now[0])
            desk = Desk(Path(tmp) / "desk.sqlite")
            event = parse_feed(RSS)[0]
            desk.ingest(event)
            out.enqueue(event)
            for attempt in range(3):
                self.assertEqual(len(out.pending()), 1)
                out.begin(event["id"])
                out.queued(event["id"], "queue-ack")
                now[0] += 901
                reconcile(desk, out)
            self.assertEqual(out.get(event["id"])["status"], "exhausted")
            self.assertEqual(out.pending(), [])

    def test_cli_delivery_uses_host_identity_and_retains_trace(self):
        from desk.worker import deliver_cli

        with (
            tempfile.TemporaryDirectory() as tmp,
            patch("desk.worker.subprocess.run") as run,
        ):
            run.return_value.returncode = 0
            run.return_value.stdout = '{"success":true,"data":{"thread_id":"thread-1","message":{"text":"Recorded"}}}'
            run.return_value.stderr = ""
            result = deliver_cli("event-1", Path(tmp))
            self.assertEqual(result, "thread-1")
            self.assertIn("event.id=event-1", run.call_args.args[0])
            self.assertTrue(list(Path(tmp).glob("*.json")))

    def test_parses_and_labels_live_excerpt(self):
        e = parse_feed(RSS)[0]
        self.assertEqual(e["news_mode"], "live")
        self.assertEqual(e["body_kind"], "rss_excerpt")
        self.assertIn("New product details.", e["body"])
        self.assertEqual(e["quote"], None)
        self.assertEqual(e["id"], parse_feed(RSS)[0]["id"])

    def test_missing_timestamp_not_replaced_with_now(self):
        e = parse_feed(
            RSS.replace(b"<pubDate>Wed, 02 Dec 2026 19:00:00 GMT</pubDate>", b"")
        )[0]
        self.assertIsNone(e["published_at"])

    def test_failed_delivery_stays_pending_and_retry_has_new_thread(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Outbox(Path(tmp) / "out.sqlite")
            e = parse_feed(RSS)[0]
            out.enqueue(e)
            out.enqueue(e)
            self.assertEqual(len(out.pending()), 1)
            a = out.begin(e["id"])
            out.fail(e["id"], "timeout")
            b = out.begin(e["id"])
            self.assertNotEqual(a, b)
            out.queued(e["id"], "apollo-event-id")
            self.assertEqual(len(out.pending()), 0)
            self.assertEqual(out.get(e["id"])["status"], "queued")
            self.assertNotEqual(out.get(e["id"])["status"], "completed")

    def test_queue_ack_requires_later_ledger_receipt(self):
        from desk.ledger import Desk
        from desk.worker import reconcile

        with tempfile.TemporaryDirectory() as tmp:
            desk = Desk(Path(tmp) / "desk.sqlite")
            out = Outbox(Path(tmp) / "out.sqlite")
            e = parse_feed(RSS)[0]
            desk.ingest(e)
            out.enqueue(e)
            out.begin(e["id"])
            out.queued(e["id"], "accepted-by-apollo")
            self.assertEqual(reconcile(desk, out), 0)
            desk.record(
                dict(
                    event_id=e["id"],
                    ticker="MSFT",
                    outcome="blocked_dependency",
                    reason="No market data",
                    program_version="1.0.0",
                )
            )
            self.assertEqual(reconcile(desk, out), 1)
            self.assertEqual(out.get(e["id"])["status"], "completed")

    def test_commit_receipt_wins_over_failed_or_exhausted_transport(self):
        from desk.ledger import Desk
        from desk.worker import reconcile

        for attempts in (1, 3):
            with self.subTest(attempts=attempts), tempfile.TemporaryDirectory() as tmp:
                desk = Desk(Path(tmp) / "desk.sqlite")
                out = Outbox(Path(tmp) / "out.sqlite")
                event = parse_feed(RSS)[0]
                desk.ingest(event)
                out.enqueue(event)
                for _ in range(attempts):
                    out.begin(event["id"])
                    out.fail(event["id"], "TimeoutError")
                # The server committed even though its response was lost.
                desk.record(
                    dict(
                        event_id=event["id"],
                        ticker="MSFT",
                        outcome="blocked_dependency",
                        program_version="1.0.0",
                    )
                )
                self.assertEqual(reconcile(desk, out), 1)
                self.assertEqual(out.get(event["id"])["status"], "completed")
                self.assertIsNone(out.get(event["id"])["error"])
                self.assertEqual(out.pending(), [])
