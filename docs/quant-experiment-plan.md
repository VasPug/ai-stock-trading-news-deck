# Quant signal experiment protocol — December 2, 2026

Owner request: add mathematical indicators and event-dependent rules, test improvement/regression, choose the best supported variant, and retain experiment history. This protocol is fixed before new price returns are calculated. Implementation uses Python standard library and the existing offline P&L engine; no real trading.

## Candidates (no threshold search)

All variants retain favorable, text-supported interpretation and SMA5 > SMA20. Unfavorable/irrelevant events mean no purchase; ambiguous evidence requires review. Existing source, freshness, cash, exposure and uniqueness constraints remain mandatory for any actual agent order.

1. `baseline`: current favorable + SMA5 > SMA20 rule.
2. `rsi_guard`: baseline plus RSI14 in [50,70]. Test whether avoiding weak/overextended momentum reduces losses.
3. `band_guard`: baseline plus closing-price Bollinger z-score in [0,2]. Test whether avoiding entries below the mean or above the upper band helps.
4. `event_confirmation`: favorable earnings require RSI14 >=50 and z-score <=2; favorable product/acquisition require RSI14 in [50,70] and z-score in [0,2]; regulatory/macro/other events require review rather than an automatic purchase. Every purchase still requires the baseline trend. Test event-dependent confirmation rather than blanket indicator filtering.

RSI uses Wilder smoothing: mean gains/losses over the first 14 changes, then `(prior*13+current)/14`, from the trailing 100 strictly pre-publication closes. Zero losses yields 100; zero gains yields 0; a flat series yields 50. Bollinger z-score is `(last_close-SMA20)/population_std20`; flat series yields zero. Bands are SMA20 ±2 standard deviations. These thresholds are hypotheses, not established profitable rules. [RSI reference](https://www.tradingview.com/support/solutions/43000502338-relative-strength-index-rsi/) and [Bollinger reference](https://www.fidelity.com/learning-center/trading-investing/technical-analysis/technical-indicator-guide/bollinger-bands).

## Dataset and split

Include every calendar-2024 quarterly earnings announcement for NVDA, MSFT and AMD (12 events), using a consistent total-revenue/year-over-year factual summary rather than selecting good/bad passages. Add four explicitly purposive examples for event routing: NVIDIA Blackwell announcement (March 18), Microsoft Copilot+ PCs (May 20), European Commission Teams objections (June 25), and AMD's announced ZT Systems acquisition (August 19). Source URLs and date-precision limits are retained; summaries are labeled paraphrases, not full articles. Original three-event profitability evidence remains unchanged and is not a holdout.

Apollo interprets each summary once, before scoring returns. Preserve raw traces, receipts, supported passages, engine fingerprint, costs and latency. Do not substitute expected labels if Apollo disagrees or a call fails. A failed capture blocks the comparison until fixed or explicitly reported incomplete. Exact timestamps/quotes remain unknown, so actual historical receipts remain non-trading; strategy scoring is conditional research.

Selection: publication dates before July 1, 2024. Validation: dates on/after July 1. All prices strictly before each publication feed indicators. Forward prices enter scoring only. Warmup starts in 2023. Same split, events, inference labels, next-session entry, five-session exit, $100 notional, $10,000 initial capital, 10bps slippage + $0.01 each side across all variants. Retain 1/20-session and 25bps cost sensitivity, but never select on them.

## Choice, reporting and tracking

Rank selection-set variants by net trading P&L, then fewer added rules (baseline wins exact ties). A challenger needs at least three trades on each split, >$0.01 net improvement over baseline on each split, no greater daily-close drawdown on each split, positive validation excess versus timing-matched SPY, and nonnegative validation improvement under 25bps costs. Pick once on selection data; do not pick a new challenger from validation results. If the selected challenger fails, retain baseline and explain why. This conservative selection rule is our implementation choice under the owner's instruction to evaluate and choose.

Record all variant decisions, features, trades, equity curves, P&L, costs, matched benchmark excess, win rate, drawdown, source/code/config hashes and promotion checks. Keep a machine-readable experiment record and Markdown comparison in Git. Use Apollo run notes/annotations and its build bundle for links/context if supported; do not present external P&L as a native Apollo judge verdict. Validate any chosen agent change and run affected native scenarios; existing safety rules cannot be loosened for returns.

This is a small retrospective chronological validation, not a truly unseen model holdout or evidence of investment edge. Product/regulatory/acquisition samples are sparse and purposive. No threshold tuning after seeing validation. If no challenger proves an improvement, keeping the original rule is a valid outcome.

## Implementation and verification

- Add indicator and event-rule tests before `desk/strategy.py`; cover warmup, non-finite prices, flat/monotonic series, exact threshold boundaries, future-data exclusion, event actions and immutable safety vetoes.
- Freeze sourced events and market archives under `fixtures/experiments/`; capture original Apollo judgments independently of outcome prices.
- Add a deterministic comparison/report command with selection and promotion tests. Preserve previous P&L report and add offline reproduction to CI.
- Record platform evidence and experiment history, independently review, run all tests/lint, then update the private VasPug repository and ZIP.
