# Quant experiment results

**Chosen rule: `baseline`.** Baseline has the best training profit, with simpler rules winning ties.

[Frozen protocol](https://github.com/VasPug/ai-stock-trading-news-deck/blob/main/docs/quant-experiment-plan.md) · [Full machine-readable experiment](https://github.com/VasPug/ai-stock-trading-news-deck/blob/main/evidence/experiments/quant-v1/results.json)

Four predeclared variants share the same 16 actual Apollo interpretations and execution assumptions. Nine events before July 2024 select a challenger; seven later events validate it. All use $100 notional, five-session exits, 10bps slippage and $0.01 commission per side. These are conditional historical price returns, excluding dividends; no actual historical receipt placed an order.

## Improvement or regression

| Split | Variant | Trades | Net trading P&L | Change vs baseline | Return on $10,000 | Max drawdown | Matched SPY excess |
|---|---|---:|---:|---:|---:|---:|---:|
| training | baseline | 6 | $+21.7779 | $+0.0000 | 0.2178% | 0.0752% | $+20.8149 |
| training | rsi_guard | 4 | $+21.2894 | $-0.4885 | 0.2129% | 0.0434% | $+22.0764 |
| training | band_guard | 6 | $+21.7779 | $+0.0000 | 0.2178% | 0.0752% | $+20.8149 |
| training | event_confirmation | 6 | $+21.7779 | $+0.0000 | 0.2178% | 0.0752% | $+20.8149 |
| validation | baseline | 4 | $-24.8645 | $+0.0000 | -0.2486% | 0.2560% | $-25.9696 |
| validation | rsi_guard | 4 | $-24.8645 | $+0.0000 | -0.2486% | 0.2560% | $-25.9696 |
| validation | band_guard | 3 | $-25.8029 | $-0.9383 | -0.2580% | 0.2653% | $-24.4436 |
| validation | event_confirmation | 3 | $-25.8029 | $-0.9383 | -0.2580% | 0.2653% | $-24.4436 |

Training selected `baseline`. Validation did not select a replacement winner.


## Event and mathematical rules

- Baseline: favorable supported event and SMA5 > SMA20.
- RSI guard: baseline plus Wilder RSI14 between 50 and 70 inclusive.
- Bollinger guard: baseline plus close between SMA20 and its upper two-standard-deviation band.
- Event confirmation: favorable earnings require baseline, RSI >=50 and z <=2. Favorable product/acquisition require baseline, RSI 50–70 and z 0–2. Regulatory/macro/other favorable events go to review. Adverse events abstain; ambiguity goes to review.
- No indicator may override source, timestamp, quote, cash, exposure or duplicate-order constraints.

## Holding-period and cost sensitivity

| Split | Variant | 1-session P&L | 20-session P&L | 5-session P&L at 25bps |
|---|---|---:|---:|---:|
| training | baseline | $+7.5829 | $+55.1767 | $+19.9150 |
| training | rsi_guard | $+9.1486 | $+48.9267 | $+20.0272 |
| training | band_guard | $+7.5829 | $+55.1767 | $+19.9150 |
| training | event_confirmation | $+7.5829 | $+55.1767 | $+19.9150 |
| validation | baseline | $-7.9926 | $-12.9339 | $-25.9885 |
| validation | rsi_guard | $-7.9926 | $-12.9339 | $-25.9885 |
| validation | band_guard | $-5.6079 | $-14.5474 | $-26.6244 |
| validation | event_confirmation | $-5.6079 | $-14.5474 | $-26.6244 |

## Costs, coverage and limits

- Buy every event, training: $+24.1922 after trading costs.
- Buy every event, validation: $-51.4913 after trading costs.
- Apollo calls: 16; reported total USD: 0.037374484. Reused across all variants, not charged once per strategy. The paired deltas therefore have equal inference costs.
- Capture latency: median 7.088s; descriptive p95 8.432s (n=16).
- Actual historical receipts: zero orders and $0 trading P&L, before inference costs.
- Full per-event features, reasons, hypothetical trades, win rates, profit factors, equity curves, source URLs, trace links and hashes are in the JSON.
- Original three-case profitability evidence remains intact. These comparisons use a new uniform revenue-summary corpus; AMD's April event now describes total revenue growth, rather than the old gaming-segment decline excerpt.
- Small, selected, retrospective sample; no claim of investment edge. No live strategy switch is justified solely by this study.

## Reproduce and track

Run `python3 scripts/report_experiments.py --check` offline; omit `--check` to regenerate. Raw Apollo captures and the frozen comparison are under `evidence/experiments/quant-v1/`. Read [experiment history](https://github.com/VasPug/ai-stock-trading-news-deck/blob/main/docs/experiment-log.md) for platform links, selection decisions and subsequent changes.

Native event-routing regression: reg-d285b37d50af, five passed, zero failed/unrun; external P&L comparison attached as a run annotation. No program declarations or live branch changed.
