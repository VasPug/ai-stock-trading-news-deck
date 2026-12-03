# AI News Desk

A private Apollo-1 Beta take-home that turns technology news into an auditable **fictional** portfolio decision. Apollo interprets the article and applies declared rules; a Python service records the decision and safely reserves $100 when eligible. There is no brokerage connection or real fill.

**Review path:** [architecture](docs/design.md) → [results](docs/results.md) → [how to run it](docs/runbook.md) → [raw evidence](evidence/README.md). [Private Apollo draft v0.3](https://apollo.aui.io/?org=6b0f45706184ce2cb7d232f9&account=6b0f45706184ce2cb7d232fb&agent=6b10af3ac3660743a44c30a5&version=6b10af3ac3660743a44c30a6%40v0.3) requires organization access.

## What it does

1. A worker saves a BBC technology RSS excerpt and delivers its event ID to Apollo.
2. Apollo identifies a watched company or marks it unresolved/outside, classifies the development, and quotes exact supporting text. Declared rules choose an order, no trade, dependency block, or review.
3. The service checks the order rules again inside a SQLite transaction. It stores a receipt; retries return the same result.

A simulated purchase needs trusted news no more than 24 hours old, a favorable supported interpretation, 20 completed closes with SMA5 > SMA20, a quote no more than 15 minutes old, at least $100 available, and post-order ticker exposure at most 10%. Missing or future timestamps fail. See the [declarations](ai-news-desk/bundle/src), [worker](desk/worker.py), and [ledger](desk/ledger.py).

## What the evidence says

| Check | Result |
|---|---|
| Final scripted Apollo regression | 24/24 passed |
| Changing-evidence demonstration | Two linked-attempt runs passed all six state assertions |
| Historical receipts | Three no-trade decisions; $0 actual trading P&L |
| Expanded hypothetical strategy replay | Baseline +$21.78 on earlier events, −$24.86 on later validation |

The [results scorecard](docs/results.md) links every claim to full reports and retained failures. The positive three-event replay is hypothetical; the later loss does not support an investment-edge claim.

## Run and status

`make check` runs local tests, lint, formatting, and offline report checks. See the [runbook](docs/runbook.md) for setup and the [submission guide](docs/submission-guide.md) for reviewer commands.

The private draft and CLI delivery were demonstrated. Stable hosting, reviewer organization access, and live Events API verification remain open. Live market quotes are unavailable, so live articles cannot qualify for a simulated purchase. Generic conversational requests and same-thread recovery have documented failures.

AI assistance: Codex helped create and review code, declarations, fixtures, and docs; Apollo assisted design and evaluation. Raw evidence is retained.
