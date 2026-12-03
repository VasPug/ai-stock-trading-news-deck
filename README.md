# AI News Desk

An Apollo-1 Beta take-home that turns technology news into a fictional portfolio decision, with a $100 reservation when eligible. No brokerage connection or real fill.

## Did it make money?

**No real money was made.** The three retained historical decisions placed **zero orders**: $0 trading P&L, with a small Apollo call cost.

Two separate offline replays assume historical execution:

- **Three-event replay:** one hypothetical $100 trade made **$8.07** after assumed costs over five sessions. Original receipts still say no trade. [Details](docs/profitability-results.md).
- **16-event experiment:** the active baseline made **$21.78** on nine earlier events, then **lost $24.86** on seven later events: a **$3.09 combined loss** before Apollo costs. [Details](docs/quant-experiment-results.md).

These are selected retrospective samples, not evidence of a profitable strategy.

## Current rules

Apollo may request a simulated order only when **all** checks pass:

1. The company is NVDA, MSFT, GOOGL, AMZN, META, AMD, or AAPL; the source is BBC technology RSS (or synthetic wire in tests), and the article is no more than 24 hours old.
2. The development is clearly favorable and supported by an exact article passage.
3. At least 20 completed daily closes exist, with the five-day average above the 20-day average (**SMA5 > SMA20**).
4. A valid quote is no more than 15 minutes old; at least $100 is available; the order leaves ticker exposure at or below 10% of marked portfolio value.

Missing or future timestamps fail. Unclear evidence goes to review; other failures produce no trade or a dependency block. The service rechecks rules in SQLite and makes retries idempotent. [Architecture](docs/architecture.md) · [Two-page design note](docs/design.pdf) · [Apollo declarations](ai-news-desk/bundle/src) · [Ledger](desk/ledger.py).

## Experiments tried

**Hypothetical net P&L** on the same 16 Apollo interpretations: $100 trades, five-session exits, assumed trading costs. Only baseline is active.

| Rule | Earlier 9 events | Later 7 events | Decision |
|---|---:|---:|---|
| Baseline: favorable evidence + SMA trend | **+$21.78** | **−$24.86** | Retained |
| Baseline + RSI14 between 50 and 70 | +$21.29 | −$24.86 | Rejected |
| Baseline + Bollinger20 guard | +$21.78 | −$25.80 | Rejected |
| Baseline + event-specific confirmation | +$21.78 | −$25.80 | Rejected |

The baseline stayed because no candidate improved it. **None made money in validation.** [Full protocol, per-event results, and sensitivity checks](docs/quant-experiment-results.md).

## Where it stands

Scripted rule regression: **24/24 passed**. Live RSS delivery through the CLI produced receipts, but no live market quotes or history are available, so live purchases remain blocked. Generic requests and same-thread recovery failed; stable hosting and live Events API delivery remain unverified. [Results scorecard](docs/results.md) · [Runbook](docs/runbook.md) · [Raw evidence](evidence/README.md).

[Private Apollo draft v0.3](https://apollo.aui.io/?org=6b0f45706184ce2cb7d232f9&account=6b0f45706184ce2cb7d232fb&agent=6b10af3ac3660743a44c30a5&version=6b10af3ac3660743a44c30a6%40v0.3) requires organization access. AI assistance: Codex helped create and review code, declarations, fixtures, and docs; Apollo assisted design and evaluation. Raw evidence is retained.
