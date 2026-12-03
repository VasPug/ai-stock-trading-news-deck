import concurrent.futures
import copy
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from desk.fixtures import fixture_events, stamp
from desk.ledger import Desk, GuardError

NOW = datetime(2026, 12, 2, 20, tzinfo=timezone.utc)


class AdaptationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.desk = Desk(Path(self.tmp.name) / "desk.sqlite", clock=lambda: NOW)
        self.event = copy.deepcopy(fixture_events(NOW)[0])
        self.event["quote"]["as_of"] = stamp(NOW - timedelta(minutes=16))
        self.desk.ingest(self.event)
        self.body = dict(
            event_id="accepted",
            ticker="NVDA",
            sentiment="favorable",
            evidence=self.event["body"],
            event_type="earnings",
            program_version="1.0.0",
            outcome="blocked_dependency",
        )
        self.blocked = self.desk.record(self.body)

    def tearDown(self):
        self.tmp.cleanup()

    def refresh(self):
        quote = dict(self.event["quote"], as_of=stamp(NOW))
        return self.desk.refresh_market(
            "accepted", "quote-update-1", quote, self.event["closes"], "mocked"
        )

    def test_new_market_evidence_reopens_only_blocked_case(self):
        self.assertEqual(self.desk.submit_order(self.body), self.blocked)
        self.assertEqual(self.refresh(), 1)
        self.assertEqual(self.refresh(), 1)
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
            receipts = list(
                pool.map(lambda _: self.desk.submit_order(self.body), range(16))
            )
        self.assertEqual(len({r["receipt_id"] for r in receipts}), 1)
        self.assertEqual(receipts[0]["outcome"], "simulated_order_accepted")
        self.assertEqual(receipts[0]["snapshot"]["market_revision"], 1)
        self.assertEqual(self.desk.account("accepted")["reserved_cents"], 10000)
        self.assertEqual(
            [r["outcome"] for r in self.desk.decision_history("accepted", "NVDA")],
            ["blocked_dependency", "simulated_order_accepted"],
        )
        self.assertEqual(self.desk.event("accepted"), self.event)

    def test_changed_update_identity_and_stale_refresh_are_refused(self):
        self.refresh()
        with self.assertRaises(GuardError):
            self.desk.refresh_market(
                "accepted",
                "quote-update-1",
                dict(self.event["quote"], price="200", as_of=stamp(NOW)),
                self.event["closes"],
                "mocked",
            )
        with self.assertRaises(GuardError):
            self.desk.refresh_market(
                "accepted", "stale", self.event["quote"], self.event["closes"], "mocked"
            )

    def test_stale_decision_retry_cannot_block_a_new_revision(self):
        self.refresh()
        with self.assertRaises(GuardError):
            self.desk.record(dict(self.body, market_revision=0))
        accepted = self.desk.submit_order(dict(self.body, market_revision=1))
        self.assertEqual(accepted["outcome"], "simulated_order_accepted")
        self.assertEqual(self.desk.account("accepted")["reserved_cents"], 10000)

    def test_stale_review_cannot_replace_a_dependency_block(self):
        self.refresh()
        with self.assertRaises(GuardError):
            self.desk.record(
                dict(self.body, outcome="review_required", market_revision=0),
                review=True,
            )
        self.assertEqual(len(self.desk.decision_history("accepted", "NVDA")), 1)

    def test_fresh_update_still_cannot_override_limits_or_expire_at_commit(self):
        self.refresh()
        with self.assertRaises(GuardError):
            self.desk.submit_order(dict(self.body, market_revision=0))
        with self.assertRaises(GuardError):
            self.desk.submit_order(
                dict(self.body, amount_cents=900000, simulated=False)
            )
        self.desk.clock = lambda: NOW + timedelta(minutes=16)
        with self.assertRaises(GuardError):
            self.desk.submit_order(self.body)
        self.assertEqual(self.desk.account("accepted")["reserved_cents"], 0)
