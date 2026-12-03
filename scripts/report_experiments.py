"""Generate or verify the frozen quant-v1 comparison without network/model calls."""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from desk.experiments import build

ROOT = Path(__file__).resolve().parents[1]


def markdown(report):
    choice = report["choice"]
    lines = [
        "# Quant experiment results",
        "",
        f"**Chosen rule: `{choice['active_variant']}`.** {choice['reason']}.",
        "",
        "[Frozen protocol](quant-experiment-plan.md) · [Full machine-readable experiment](../evidence/experiments/quant-v1/results.json)",
        "",
        "Four predeclared variants share the same 16 actual Apollo interpretations and execution assumptions. "
        "Nine events before July 2024 select a challenger; seven later events validate it. "
        "All use $100 notional, five-session exits, 10bps slippage and $0.01 commission per side. "
        "These are conditional historical price returns, excluding dividends; no actual historical receipt placed an order.",
        "",
        "## Improvement or regression",
        "",
        "| Split | Variant | Trades | Net trading P&L | Change vs baseline | Return on $10,000 | Max drawdown | Matched SPY excess |",
        "|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for split, scores in report["scores"].items():
        baseline = scores["baseline"]["net_pnl_usd"]
        for variant, r in scores.items():
            lines.append(
                f"| {split} | {variant} | {r['trade_count']} | ${r['net_pnl_usd']:+.4f} "
                f"| ${r['net_pnl_usd'] - baseline:+.4f} | {r['return_on_initial_capital_pct']:.4f}% "
                f"| {r['max_drawdown_pct']:.4f}% | ${r['excess_vs_spy_usd']:+.4f} |"
            )
    lines += [
        "",
        f"Training selected `{choice['selected_on_training']}`. Validation did not select a replacement winner.",
        "",
    ]
    for name, passed in choice["checks"].items():
        lines.append(f"- {name}: {'PASS' if passed else 'FAIL'}")
    lines += [
        "",
        "## Event and mathematical rules",
        "",
        "- Baseline: favorable supported event and SMA5 > SMA20.",
        "- RSI guard: baseline plus Wilder RSI14 between 50 and 70 inclusive.",
        "- Bollinger guard: baseline plus close between SMA20 and its upper two-standard-deviation band.",
        "- Event confirmation: favorable earnings require baseline, RSI >=50 and z <=2. "
        "Favorable product/acquisition require baseline, RSI 50–70 and z 0–2. "
        "Regulatory/macro/other favorable events go to review. Adverse events abstain; ambiguity goes to review.",
        "- No indicator may override source, timestamp, quote, cash, exposure or duplicate-order constraints.",
        "",
        "## Holding-period and cost sensitivity",
        "",
        "| Split | Variant | 1-session P&L | 20-session P&L | 5-session P&L at 25bps |",
        "|---|---|---:|---:|---:|",
    ]
    for split, variants in report["sensitivity"].items():
        for variant, r in variants.items():
            lines.append(
                f"| {split} | {variant} | ${r['one_session']['net_pnl_usd']:+.4f} "
                f"| ${r['twenty_sessions']['net_pnl_usd']:+.4f} | ${r['stress_cost']['net_pnl_usd']:+.4f} |"
            )
    lines += ["", "## Costs, coverage and limits", ""]
    for split, result in report["buy_every_event"].items():
        lines.append(
            f"- Buy every event, {split}: ${result['net_pnl_usd']:+.4f} after trading costs."
        )
    inf = report["inference"]
    lines += [
        f"- Apollo calls: {inf['calls']}; reported total USD: {inf['reported_usd']}. "
        "Reused across all variants, not charged once per strategy. The paired deltas therefore have equal inference costs.",
        f"- Capture latency: median {inf['client_wall_median_s']:.3f}s; descriptive p95 {inf['client_wall_p95_s']:.3f}s (n=16).",
        "- Actual historical receipts: zero orders and $0 trading P&L, before inference costs.",
        "- Full per-event features, reasons, hypothetical trades, win rates, profit factors, equity curves, source URLs, trace links and hashes are in the JSON.",
        "- Original three-case profitability evidence remains intact. These comparisons use a new uniform revenue-summary corpus; AMD's April event now describes total revenue growth, rather than the old gaming-segment decline excerpt.",
        "- Small, selected, retrospective sample; no claim of investment edge. No live strategy switch is justified solely by this study.",
        "",
        "## Reproduce and track",
        "",
        "Run `python3 scripts/report_experiments.py --check` offline; omit `--check` to regenerate. "
        "Raw Apollo captures and the frozen comparison are under `evidence/experiments/quant-v1/`. "
        "Read [experiment history](experiment-log.md) for platform links, selection decisions and subsequent changes.",
    ]
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    report = build(ROOT)
    for name, content in {
        "evidence/experiments/quant-v1/results.json": json.dumps(report, indent=2)
        + "\n",
        "docs/quant-experiment-results.md": markdown(report),
    }.items():
        target = ROOT / name
        if args.check:
            if not target.exists() or target.read_text() != content:
                raise SystemExit(f"Stale experiment evidence: {name}")
        else:
            target.write_text(content)
    print(
        "Experiment evidence matches frozen inputs"
        if args.check
        else "Wrote quant experiment evidence"
    )


if __name__ == "__main__":
    main()
