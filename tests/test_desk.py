import concurrent.futures
import copy
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from desk.fixtures import fixture_events
from desk.ledger import Desk, GuardError

NOW = datetime(2026, 12, 2, 20, tzinfo=timezone.utc)


class LedgerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.desk = Desk(Path(self.tmp.name) / "desk.sqlite", clock=lambda: NOW)
        self.events = fixture_events(NOW)
        self.desk.seed(self.events)

    def tearDown(self):
        self.tmp.cleanup()

    def submit(self, event_id="accepted", **overrides):
        body = dict(
            event_id=event_id,
            ticker="NVDA",
            sentiment="favorable",
            evidence="NVIDIA reported revenue growth of 30 percent.",
            event_type="earnings",
            program_version="1.0.0",
        )
        body.update(overrides)
        return self.desk.submit_order(body)

    def test_accept_reserves_without_fill(self):
        r = self.submit()
        self.assertEqual(r["outcome"], "simulated_order_accepted")
        self.assertEqual(self.desk.account("accepted")["reserved_cents"], 10000)
        self.assertEqual(self.desk.account("accepted")["cash_cents"], 1000000)
        self.assertNotIn("fill_price", r)

    def test_retry_after_commit_returns_identical_receipt(self):
        first = self.submit()
        self.assertEqual(first, self.submit())
        self.assertEqual(len(self.desk.orders("accepted")), 1)
        self.assertEqual(self.desk.account("accepted")["reserved_cents"], 10000)

    def test_concurrent_duplicate_reserves_once(self):
        with concurrent.futures.ThreadPoolExecutor(max_workers=12) as pool:
            rows = list(pool.map(lambda _: self.submit(), range(24)))
        self.assertEqual(len({r["receipt_id"] for r in rows}), 1)
        self.assertEqual(self.desk.account("accepted")["reserved_cents"], 10000)

    def test_refusals_leave_cash_unchanged(self):
        for event in [
            "cash",
            "exposure",
            "stale_quote",
            "missing_history",
            "future_news",
            "missing_timestamp",
            "stale_news",
            "untrusted",
            "downtrend",
            "missing_valuation",
            "future_quote",
            "invalid_price",
            "duplicate_close",
        ]:
            with self.subTest(event=event):
                with self.assertRaises(GuardError):
                    self.submit(event)
                self.assertEqual(self.desk.account(event)["reserved_cents"], 0)

    def test_unfavorable_or_unsupported_interpretation_refused(self):
        for changes in [
            dict(sentiment="ambiguous"),
            dict(sentiment="unfavorable"),
            dict(evidence="A claim the article does not contain."),
            dict(evidence=123),
            dict(ticker="TSLA"),
            dict(program_version="other"),
        ]:
            with self.subTest(changes=changes):
                with self.assertRaises(GuardError):
                    self.submit(**changes)

    def test_quote_rechecked_at_commit(self):
        self.assertTrue(self.desk.snapshot("accepted", "NVDA")["quote_fresh"])
        self.desk.clock = lambda: NOW + timedelta(minutes=16)
        with self.assertRaises(GuardError):
            self.submit()

    def test_changed_order_terms_are_refused(self):
        for terms in [{"amount_cents": 900000}, {"simulated": False}]:
            with self.subTest(terms=terms), self.assertRaises(GuardError):
                self.submit(**terms)
        self.assertEqual(self.desk.account("accepted")["reserved_cents"], 0)

    def test_exact_exposure_boundary_is_allowed(self):
        event = copy.deepcopy(self.events[0])
        event.update(id="boundary", desk_id="boundary")
        event["positions"] = {
            "NVDA": {"quantity": "8", "price": "125", "as_of": event["quote"]["as_of"]}
        }
        self.desk.ingest(event)
        self.assertEqual(self.submit("boundary")["reserved_cents"], 10000)

    def test_twenty_completed_closes_only(self):
        snap = self.desk.snapshot("accepted", "NVDA")
        self.assertEqual(snap["close_count"], 20)
        self.assertGreater(snap["sma5"], snap["sma20"])
        self.assertEqual(snap["history_mode"], "mocked")

    def test_review_and_decision_idempotent(self):
        body = dict(
            event_id="ambiguous",
            ticker="UNRESOLVED",
            reason="Ambiguous company",
            outcome="review_required",
            evidence="The chipmaker announced a product.",
            program_version="1.0.0",
        )
        a = self.desk.record(body, review=True)
        self.assertEqual(a, self.desk.record(body, review=True))
        self.assertEqual(a["outcome"], "review_required")
        with self.assertRaises(GuardError):
            self.desk.record(dict(body, outcome="simulated_order_accepted"))

    def test_distinct_events_cannot_race_past_exposure(self):
        events = []
        for i in range(12):
            e = copy.deepcopy(self.events[0])
            e["id"] = f"race-{i}"
            e["desk_id"] = "race"
            events.append(e)
        self.desk.seed(events)

        def attempt(i):
            try:
                return self.submit(f"race-{i}")["outcome"]
            except GuardError:
                return "refused"

        with concurrent.futures.ThreadPoolExecutor(max_workers=12) as pool:
            results = list(pool.map(attempt, range(12)))
        self.assertEqual(results.count("simulated_order_accepted"), 10)
        self.assertEqual(self.desk.account("race")["reserved_cents"], 100000)

    def test_dependency_timeout_never_becomes_fixture_success(self):
        with self.assertRaises(TimeoutError):
            self.desk.snapshot("timeout", "NVDA")

    def test_event_id_collision_does_not_replace_evidence(self):
        event = copy.deepcopy(self.events[0])
        event["body"] = "Different contents"
        with self.assertRaises(GuardError):
            self.desk.ingest(event)

    def test_simulation_can_be_voided_without_refunding_twice(self):
        self.submit()
        first = self.desk.void_simulation("accepted", "NVDA")
        self.assertEqual(first, self.desk.void_simulation("accepted", "NVDA"))
        self.assertEqual(self.desk.account("accepted")["reserved_cents"], 0)
        self.assertEqual(self.submit()["outcome"], "simulation_voided")
