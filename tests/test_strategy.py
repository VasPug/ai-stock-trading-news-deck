import unittest
from datetime import date, timedelta

from desk import strategy


def closes(values):
    return [
        {"date": (date(2023, 1, 1) + timedelta(days=i)).isoformat(), "close": v}
        for i, v in enumerate(values)
    ]


class StrategyTests(unittest.TestCase):
    def test_wilder_rsi_matches_known_initial_average_after_flat_updates(self):
        sample = [
            44.34,
            44.09,
            44.15,
            43.61,
            44.33,
            44.83,
            45.10,
            45.42,
            45.84,
            46.08,
            45.89,
            46.03,
            45.61,
            46.28,
            46.28,
        ]
        f = strategy.indicators(closes(sample + [46.28] * 85), "2024-01-01")
        self.assertAlmostEqual(f["rsi14"], 70.464135, places=5)

    def test_flat_up_and_down_rsi_and_population_bands(self):
        for values, expected in (
            ([100] * 100, 50),
            (list(range(1, 101)), 100),
            (list(range(100, 0, -1)), 0),
        ):
            with self.subTest(expected=expected):
                f = strategy.indicators(closes(values), "2024-01-01")
                self.assertEqual(f["rsi14"], expected)
        f = strategy.indicators(closes([10] * 80 + list(range(1, 21))), "2024-01-01")
        self.assertAlmostEqual(f["sma20"], 10.5)
        self.assertAlmostEqual(f["bb_z20"], 1.647508942, places=8)
        self.assertEqual(
            strategy.indicators(closes([100] * 100), "2024-01-01")["bb_z20"], 0
        )

    def test_future_price_changes_cannot_change_features(self):
        rows = closes(list(range(1, 101)))
        expected = strategy.indicators(rows, "2023-04-11")
        for value in (0, 1, 100000, float("nan")):
            future = rows + [{"date": "2023-04-11", "close": value}]
            self.assertEqual(strategy.indicators(future, "2023-04-11"), expected)

    def test_missing_session_warmup_duplicates_and_invalid_inputs_fail(self):
        rows = closes(list(range(1, 101)))
        calendar = [r["date"] for r in rows]
        for bad in (rows[:-1], rows + rows[-1:], rows[:50] + rows[51:]):
            with self.subTest(length=len(bad)), self.assertRaises(ValueError):
                strategy.indicators(bad, "2024-01-01", session_dates=calendar)
        for value in (None, 0, -1, float("inf")):
            with self.subTest(value=value), self.assertRaises(ValueError):
                strategy.indicators(closes([100] * 99 + [value]), "2024-01-01")

    def test_event_rules_and_threshold_boundaries(self):
        base = dict(sma5=110, sma20=100, rsi14=70, bb_z20=2)
        for variant in strategy.VARIANTS:
            self.assertEqual(
                strategy.decide("favorable", "earnings", base, variant)["action"], "buy"
            )
        hot = dict(base, rsi14=71)
        self.assertEqual(
            strategy.decide("favorable", "earnings", hot, "event_confirmation")[
                "action"
            ],
            "buy",
        )
        self.assertEqual(
            strategy.decide("favorable", "product", hot, "event_confirmation")[
                "action"
            ],
            "no_trade",
        )
        for kind in ("regulatory", "macro", "other"):
            self.assertEqual(
                strategy.decide("favorable", kind, base, "event_confirmation")[
                    "action"
                ],
                "review",
            )
        for features in (
            dict(base, rsi14=49.99),
            dict(base, bb_z20=2.01),
            dict(base, sma5=100),
        ):
            self.assertEqual(
                strategy.decide(
                    "favorable", "acquisition", features, "event_confirmation"
                )["action"],
                "no_trade",
            )

    def test_sentiment_evidence_and_safety_cannot_be_overridden_by_indicators(self):
        f = dict(sma5=110, sma20=100, rsi14=60, bb_z20=1)
        for variant in strategy.VARIANTS:
            self.assertEqual(
                strategy.decide("unfavorable", "earnings", f, variant)["action"],
                "no_trade",
            )
            self.assertEqual(
                strategy.decide("ambiguous", "product", f, variant)["action"], "review"
            )
            self.assertEqual(
                strategy.decide("favorable", "product", f, variant, supported=False)[
                    "action"
                ],
                "review",
            )
            self.assertEqual(
                strategy.decide("favorable", "product", f, variant, safety_ok=False)[
                    "action"
                ],
                "blocked",
            )
        with self.assertRaises(ValueError):
            strategy.decide("favorable", "earnings", f, "typo")
