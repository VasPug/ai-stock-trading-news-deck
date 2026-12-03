import copy
import unittest

from desk import backtest


def bars(values=(100, 110, 90, 120, 110)):
    return [
        {"date": f"2024-05-{day:02}", "open": 100, "close": value}
        for day, value in zip((3, 6, 7, 8, 9), values)
    ]


def event(identity="one"):
    return {"event_id": identity, "ticker": "NVDA", "publication_date": "2024-05-02"}


class BacktestTests(unittest.TestCase):
    def test_shared_calendar_rejects_missing_entry_and_interior_sessions(self):
        calendar = [r["date"] for r in bars()]
        for missing in (0, 2):
            incomplete = bars() + [{"date": "2024-05-10", "open": 100, "close": 120}]
            del incomplete[missing]
            with self.subTest(missing=missing), self.assertRaises(ValueError):
                backtest.replay([event()], {"NVDA": incomplete}, session_dates=calendar)

    def test_full_archived_report_reconciles_fractional_trades(self):
        from scripts.report_profitability import build_report

        report = build_report()
        for results in report["horizons"].values():
            self.assertEqual(results["observed_receipts"]["net_pnl_usd"], 0)
            self.assertEqual(results["conditional_signal"]["trade_count"], 1)
            for result in results.values():
                self.assertAlmostEqual(
                    result["ending_equity_usd"] - 10000, result["net_pnl_usd"], places=8
                )

    def test_next_session_open_and_fifth_session_close_with_costs(self):
        # $100/100.1 units, sold at 109.89, less $0.02 commissions.
        result = backtest.replay([event()], {"NVDA": bars()})
        trade = result["trades"][0]
        self.assertEqual(trade["entry_date"], "2024-05-03")
        self.assertEqual(trade["exit_date"], "2024-05-09")
        self.assertAlmostEqual(result["gross_pnl_usd"], 10)
        self.assertAlmostEqual(result["net_pnl_usd"], 9.76021978, places=6)
        self.assertAlmostEqual(result["return_on_initial_capital_pct"], 0.0976022)

    def test_one_session_exit_and_publication_day_are_not_lookahead(self):
        prices = [{"date": "2024-05-02", "open": 1, "close": 10000}] + bars()
        result = backtest.replay([event()], {"NVDA": prices}, horizon=1)
        self.assertEqual(result["trades"][0]["exit_date"], "2024-05-03")
        self.assertLess(result["net_pnl_usd"], 0)

    def test_daily_drawdown_includes_open_positions_and_initial_capital(self):
        result = backtest.replay([event()], {"NVDA": bars()}, slippage_bps=0, fee=0)
        # Equity: 10000,10000,10010,9990,10020,10010. Peak drop =20/10010.
        self.assertAlmostEqual(result["max_drawdown_pct"], 0.1998002)
        self.assertEqual(result["win_rate_pct"], 100)
        self.assertIsNone(result["profit_factor"])

    def test_no_trades_does_not_invent_win_rate_or_return_on_deployment(self):
        result = backtest.replay([], {})
        self.assertEqual(result["net_pnl_usd"], 0)
        self.assertEqual(result["trade_count"], 0)
        self.assertIsNone(result["win_rate_pct"])
        self.assertIsNone(result["return_on_deployed_pct"])

    def test_losing_trade_and_profit_factor(self):
        result = backtest.replay(
            [event(), dict(event("two"), ticker="AMD")],
            {"NVDA": bars(), "AMD": bars((100, 100, 100, 100, 80))},
            slippage_bps=0,
            fee=0,
        )
        self.assertEqual(result["net_pnl_usd"], -10)
        self.assertEqual(result["profit_factor"], 0.5)
        self.assertEqual(result["win_rate_pct"], 50)

    def test_missing_future_bars_and_bad_prices_fail_instead_of_dropping(self):
        for invalid in (bars()[:4], bars() + bars()[:1]):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                backtest.replay([event()], {"NVDA": invalid})
        for value in (None, 0, -1, float("nan"), float("inf")):
            invalid = bars()
            invalid[2]["close"] = value
            with self.subTest(value=value), self.assertRaises(ValueError):
                backtest.replay([event()], {"NVDA": invalid})

    def test_duplicate_events_and_excess_exposure_are_rejected(self):
        with self.assertRaises(ValueError):
            backtest.replay([event(), event()], {"NVDA": bars()})
        with self.assertRaises(ValueError):
            backtest.replay([event()], {"NVDA": bars()}, initial_cash=500)

    def test_invalid_horizon_and_cost_assumptions_are_rejected(self):
        for args in (
            {"horizon": 0},
            {"horizon": 1.5},
            {"fee": -1},
            {"slippage_bps": 10000},
        ):
            with self.subTest(args=args), self.assertRaises(ValueError):
                backtest.replay([event()], {"NVDA": bars()}, **args)

    def test_signal_uses_actual_interpretation_and_strictly_prior_closes(self):
        from desk.historical import load_cases

        cases = load_cases()
        receipts = [
            {
                "receipt": {
                    "event_id": c["id"],
                    "ticker": c["ticker"],
                    "interpretation": "favorable",
                    "outcome": "no_trade",
                }
            }
            for c in cases
        ]
        signals = backtest.select_signals(cases, receipts)
        self.assertEqual([s["ticker"] for s in signals if s["selected"]], ["NVDA"])
        receipts[0]["receipt"]["interpretation"] = "unfavorable"
        self.assertFalse(
            any(s["selected"] for s in backtest.select_signals(cases, receipts))
        )
        changed = copy.deepcopy(cases)
        changed[0]["closes"][-1]["date"] = changed[0]["publication_date"]
        with self.assertRaises(ValueError):
            backtest.select_signals(changed, receipts)
        with self.assertRaises(ValueError):
            backtest.select_signals(cases, receipts[:-1])

    def test_archive_symbol_and_array_alignment_are_validated(self):
        archive = {
            "response": {
                "chart": {
                    "result": [
                        {
                            "meta": {"symbol": "NVDA"},
                            "timestamp": [1714743000],
                            "indicators": {"quote": [{"open": [100], "close": [110]}]},
                        }
                    ]
                }
            }
        }
        self.assertEqual(
            backtest.read_bars(archive, "NVDA"),
            [{"date": "2024-05-03", "open": 100, "close": 110}],
        )
        with self.assertRaises(ValueError):
            backtest.read_bars(archive, "SPY")
        archive["response"]["chart"]["result"][0]["indicators"]["quote"][0][
            "close"
        ] = []
        with self.assertRaises(ValueError):
            backtest.read_bars(archive, "NVDA")
