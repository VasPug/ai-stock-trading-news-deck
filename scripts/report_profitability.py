"""Reproduce profitability evidence offline; --check detects stale checked-in reports."""

import argparse
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from desk.backtest import read_bars, replay, select_signals
from desk.evidence import extract_traces
from desk.historical import load_cases

ROOT = Path(__file__).resolve().parents[1]


def build_report():
    receipts_path = ROOT / "evidence/historical-results.json"
    receipts = json.loads(receipts_path.read_text())
    signals = select_signals(load_cases(), receipts)
    selected = [s for s in signals if s["selected"]]
    observed = [
        s for s in signals if s["observed_outcome"] == "simulated_order_accepted"
    ]
    prices, sources, trace_costs = {}, {}, []
    paths = [
        receipts_path,
        ROOT / "fixtures/historical/news.json",
        ROOT / "desk/backtest.py",
        ROOT / "desk/historical.py",
        ROOT / "desk/evidence.py",
        Path(__file__),
        ROOT / "docs/profitability-method.md",
    ]
    for symbol in ("NVDA", "MSFT", "AMD", "SPY"):
        path = ROOT / f"fixtures/profitability/{symbol.lower()}-yahoo.json"
        archive = json.loads(path.read_text())
        prices[symbol] = read_bars(archive, symbol)
        sources[symbol] = {k: archive[k] for k in ("source_url", "retrieved_at")}
        paths.append(path)
        if symbol != "SPY":
            paths.append(ROOT / f"fixtures/historical/{symbol.lower()}-yahoo.json")
            matches = list(
                (ROOT / "evidence").glob(f"*-historical-{symbol.lower()}/response.json")
            )
            if len(matches) != 1:
                raise ValueError("Expected one archived historical capture per ticker")
            trace_path = matches[0]
            paths.append(trace_path)
            traces = extract_traces(json.loads(trace_path.read_text()))
            if len(traces) != 1:
                raise ValueError(
                    "Expected exactly one original inference trace per event"
                )
            trace_costs.append(
                {
                    "ticker": symbol,
                    "reported_usd": traces[0]["reported_usd"],
                    "trace_path": str(trace_path.relative_to(ROOT)),
                }
            )
    complete_cost = all(t["reported_usd"] is not None for t in trace_costs)
    inference_cost = (
        sum(t["reported_usd"] for t in trace_costs) if complete_cost else None
    )
    scenarios = {
        "observed_receipts": observed,
        "conditional_signal": selected,
        "buy_every_event": signals,
        "spy_every_event": [dict(s, ticker="SPY") for s in signals],
        "spy_selected_dates": [dict(s, ticker="SPY") for s in selected],
    }
    calendar = [row["date"] for row in prices["SPY"]]
    horizons = {
        str(h): {
            name: replay(events, prices, horizon=h, session_dates=calendar)
            for name, events in scenarios.items()
        }
        for h in (1, 5, 20)
    }
    sensitivity = {
        name: replay(
            selected, prices, slippage_bps=bps, fee=fee, session_dates=calendar
        )
        for name, bps, fee in (
            ("zero_cost", 0, 0),
            ("base", 10, 0.01),
            ("stress", 25, 0.01),
        )
    }
    return dict(
        methodology="docs/profitability-method.md",
        primary_horizon_sessions=5,
        source_revision="v0.3 original historical Apollo receipts; no new inference",
        assumptions=dict(
            notional_usd=100,
            initial_cash_usd=10000,
            slippage_bps_per_side=10,
            commission_usd_per_side=0.01,
            returns="split-adjusted price returns; dividends excluded",
        ),
        signals=signals,
        horizons=horizons,
        cost_sensitivity=sensitivity,
        inference_cost=dict(
            events=trace_costs,
            total_reported_usd=inference_cost,
            coverage_complete=complete_cost,
            infrastructure_and_data_usd=None,
        ),
        net_after_reported_inference_usd={
            name: result["net_pnl_usd"] - inference_cost if complete_cost else None
            for name, result in horizons["5"].items()
            if name in ("observed_receipts", "conditional_signal")
        },
        sources=sources,
        input_sha256={
            str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(paths)
        },
        limitations=[
            "Three hand-selected excerpts; not a held-out strategy test",
            "Current model may know historical outcomes",
            "Signal replay relaxes source, freshness and quote availability; live policy unchanged",
            "Daily bars are not executable quotes or certified point-in-time data",
            "No dividend income, idle-cash interest, taxes or infrastructure costs included",
        ],
    )


def markdown(report):
    primary = report["horizons"]["5"]
    labels = {
        "observed_receipts": "Observed receipt orders",
        "conditional_signal": "Conditional agent signal",
        "buy_every_event": "Buy every event",
        "spy_every_event": "SPY every event",
        "spy_selected_dates": "SPY on selected dates",
    }
    lines = [
        "# Profitability results",
        "",
        "Hypothetical historical price returns, generated offline from frozen inputs. "
        "These are separate from the 24/24 rule-correctness score. "
        "[Method and limitations](profitability-method.md) · [Full trades, equity curves and hashes](../evidence/profitability-results.json).",
        "",
        "## Primary result: five sessions",
        "",
        "Start with $10,000 cash. Each selected trade buys $100 at the next session open "
        "and exits at the fifth session close. Apply 10bps adverse slippage and $0.01 commission per side. "
        "Returns exclude dividends. All three historical agent receipts abstained; the conditional replay "
        "uses their original interpretations plus the pre-event trend filter under assumed historical execution.",
        "",
        "| Scenario | Trades | Gross P&L | Trading costs | Net P&L | Return on deployed | Return on $10,000 | Win rate | Max daily drawdown |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]

    def pct(value):
        return "n/a" if value is None else f"{value:.4f}%"

    for name, result in primary.items():
        lines.append(
            f"| {labels[name]} | {result['trade_count']} | ${result['gross_pnl_usd']:.4f} "
            f"| ${result['trading_cost_usd']:.4f} | ${result['net_pnl_usd']:.4f} "
            f"| {pct(result['return_on_deployed_pct'])} | {pct(result['return_on_initial_capital_pct'])} "
            f"| {pct(result['win_rate_pct'])} | {pct(result['max_drawdown_pct'])} |"
        )
    excess = (
        primary["conditional_signal"]["net_pnl_usd"]
        - primary["spy_selected_dates"]["net_pnl_usd"]
    )
    lines += [
        "",
        f"Conditional signal minus timing-matched SPY: **${excess:+.4f}**. "
        "Cash earns $0 with no interest assumption. Profit factor is in the JSON; null means "
        "undefined because there are no losing trades, not proof of an infinite edge.",
        "",
        "## Every event, including abstentions",
        "",
        "Forward P&L below is what a hypothetical $100 purchase of each ticker would have returned. "
        "Skipped rows are opportunity diagnostics, not agent trades.",
        "",
        "| Event | Original interpretation | Signal selected | Reason | Entry | Exit | Hypothetical net P&L |",
        "|---|---|---|---|---|---|---:|",
    ]
    by_id = {t["event_id"]: t for t in primary["buy_every_event"]["trades"]}
    for signal in report["signals"]:
        trade = by_id[signal["event_id"]]
        lines.append(
            f"| {signal['ticker']} {signal['publication_date']} | {signal['interpretation']} "
            f"| {signal['selected']} | {signal['reason']} | {trade['entry_date']} "
            f"| {trade['exit_date']} | ${trade['net_pnl_usd']:+.4f} |"
        )
    lines += [
        "",
        "## Holding-period sensitivity",
        "",
        "The five-session result is primary; the other horizons are not independently selected strategies.",
        "",
        "| Sessions | Conditional net P&L | Matched SPY net P&L | Buy every event net P&L |",
        "|---|---:|---:|---:|",
    ]
    for horizon, results in report["horizons"].items():
        lines.append(
            f"| {horizon} | ${results['conditional_signal']['net_pnl_usd']:+.4f} "
            f"| ${results['spy_selected_dates']['net_pnl_usd']:+.4f} "
            f"| ${results['buy_every_event']['net_pnl_usd']:+.4f} |"
        )
    lines += ["", "## Costs", ""]
    for name, result in report["cost_sensitivity"].items():
        lines.append(
            f"- {name}: conditional five-session net P&L ${result['net_pnl_usd']:+.4f}."
        )
    costs = report["inference_cost"]
    lines += [
        "",
        f"Original Apollo inference cost for all three decisions: {costs['total_reported_usd']} USD "
        f"(coverage complete: {costs['coverage_complete']}). No new model calls were made for this report.",
    ]
    for name, value in report["net_after_reported_inference_usd"].items():
        lines.append(f"- {labels[name]} after reported inference: {value} USD.")
    lines += [
        "",
        "Infrastructure/data costs are unknown; these are not all-in business profits.",
        "",
        "## Limits and reproduction",
        "",
        "Three selected excerpts and only one qualifying signal cannot establish an investment edge. "
        "No holdout, annualized Sharpe or statistical significance is claimed. "
        "The actual historical receipts remain no-trade; conditional returns are not realized profits.",
        "",
        "Run `python3 scripts/report_profitability.py` to regenerate or add `--check` to verify "
        "the checked-in JSON and this report. This is offline and runs in `make check`. "
        "The explicit `python3 scripts/fetch_profitability_prices.py` command refreshes public "
        "outcome archives and changes their hashes; it is never invoked by CI.",
    ]
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    report = build_report()
    outputs = {
        "evidence/profitability-results.json": json.dumps(report, indent=2) + "\n",
        "docs/profitability-results.md": markdown(report),
    }
    for path, content in outputs.items():
        target = ROOT / path
        if args.check:
            if not target.exists() or target.read_text() != content:
                raise SystemExit(
                    f"Stale profitability evidence: {path}; regenerate report"
                )
        else:
            target.write_text(content)
    print(
        "Profitability evidence matches frozen inputs"
        if args.check
        else "Wrote profitability evidence"
    )


if __name__ == "__main__":
    main()
