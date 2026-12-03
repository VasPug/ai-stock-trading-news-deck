# AI News Desk

A private Apollo-1 Beta take-home: interpret technology news, apply explicit rules, and record an auditable fictional decision. Apollo controls interpretation and policy; a small Python service guarantees atomic $100 reservations. No brokerage connection or actual fills. A separate historical backtest measures hypothetical profit and loss.

**Start here:** [design](docs/design.md) · [results](docs/evaluation-results.md) · [strategy experiments](docs/quant-experiment-results.md) · [profitability](docs/profitability-results.md) · [changing-evidence demo](docs/adaptation-results.md) · [submission guide](docs/submission-guide.md).

[Open the private Apollo draft (v0.3)](https://apollo.aui.io/?org=6b0f45706184ce2cb7d232f9&account=6b0f45706184ce2cb7d232fb&agent=6b10af3ac3660743a44c30a5&version=6b10af3ac3660743a44c30a6%40v0.3). Organization access is required.

## Review in five minutes

1. Read [the two-page design note](docs/design.pdf) ([Markdown](docs/design.md)).
2. Follow one [changing-evidence transcript](docs/adaptation-results.md): stale quote blocks → a trusted fresh snapshot arrives → one $100 reservation → retries and overrides add nothing. Recovery uses a new processing attempt linked to the same event; same-thread resumption failed and is documented.
3. Inspect [Apollo's declarations](ai-news-desk/bundle/src) and [the transactional ledger](desk/ledger.py).
4. Run the local checks below. No accounts, credentials or network calls are needed for tests.
5. Consult the [evidence index](evidence/README.md) for raw traces, receipts, costs and failures.

## Run the checks

Python 3.9+; the service and tests use only the standard library. Development dependencies are pinned.

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements-dev.txt
make check
```

GitHub Actions runs the same checks. Apollo evaluations and live news polling are opt-in and never run in CI. [Service, worker and Apollo setup](docs/runbook.md).

## Evidence and limits

| Check | Recorded result | What it establishes |
|---|---|---|
| Final native Apollo regression | 24/24 passed | Three-turn conversations with code-graded writes and sandbox state |
| Changing-evidence demonstration | Two independent runs passed all six assertions | Trusted evidence changes eligibility; one reservation; prior receipt retained |
| Historical checks | 3/3 passed | Narrow issuer-excerpt interpretation and pre-event daily-price calculations |
| Profitability, five-session replay | Conditional signal +$8.07 on $100; matched SPY −$2.16; buy all three events +$8.42 | One hypothetical selected trade after slippage/commissions; original agent receipts made no trades ($0 trading P&L) |
| Expanded quant comparison | Baseline +$21.78 on earlier events, −$24.86 on later validation; all three challengers tied or worsened profit | 16 actual Apollo interpretations; RSI14, Bollinger20 and event-specific candidates rejected; active baseline retained |
| Live RSS delivery | Six receipt-confirmed CLI deliveries in the captured sample | Live ingestion and real runtime/ledger integration |
| Exploratory evaluation | Failures retained | Generic wording can request clarification; it is not the verified worker contract |
| Local suite | See [latest output](evidence/local-tests.txt) and CI | Concurrency, freshness, payload checks, retry/recovery and trace handling |

Synthetic scenarios test edge cases; historical summaries and prices are labeled separately. Live quotes/history are unavailable, so live articles cannot qualify for a purchase. [Profitability](docs/profitability-results.md) and [expanded experiments](docs/quant-experiment-results.md) use explicit hypothetical execution assumptions. The later validation loses money; these samples do not establish an investment edge. Run `make profitability` or `make experiments` offline; `make check` detects stale results. [Full evaluation specification](docs/evaluation-spec.md).

## Rules

Seven tickers: NVDA, MSFT, GOOGL, AMZN, META, AMD, AAPL. Purchases require trusted news ≤24 hours old, favorable interpretation supported by exact text, 20 completed closes with SMA5 > SMA20, a quote ≤15 minutes old, $100 available cash, and post-order ticker exposure ≤10% of marked portfolio value. Missing/future timestamps fail. The ledger rechecks constraints at commit and reserves each event/ticker once.

RSI14, Bollinger20 and event-conditioned rules are implemented as research variants. They remain disabled in the active agent because the [comparison](docs/quant-experiment-results.md) did not improve on baseline; adding indicators is not itself an improvement.

## Code map

| Path | Responsibility |
|---|---|
| [Apollo program](ai-news-desk/bundle/src) | Facts, model derivations, deterministic policies and three write capabilities |
| [ledger.py](desk/ledger.py) | Snapshots, atomic reservations, revision-bound decisions and audit history |
| [service.py](desk/service.py) | Authenticated HTTP adapter; isolated synthetic conversations |
| [worker.py](desk/worker.py) | One RSS feed, durable outbox, CLI or Events API delivery |
| [historical.py](desk/historical.py) | Provenance-backed historical excerpt/price replay |
| [backtest.py](desk/backtest.py) | Separate hypothetical P&L, costs, baselines and daily equity curves |
| [strategy.py](desk/strategy.py) / [experiments.py](desk/experiments.py) | RSI/Bollinger research candidates, event rules, frozen comparison and promotion checks |
| [tests](tests) / [native scenarios](ai-news-desk/bundle/build/scenarios.yaml) | Local invariants/integration checks and Apollo conversation tests |
| [scripts](scripts) | Reproduction, sandbox provisioning, evidence reports and packaging |

The private draft and local CLI demo are verified. Stable hosting, reviewer organization access and live Events API verification remain deployment tasks. Generic conversational autonomy and same-thread recovery are known limitations. [Review findings](docs/code-review.md) · [improvement log](docs/improvement-log.md) · [platform feedback](docs/platform-feedback.md) · [next week](docs/next-week.md).

AI assistance: OpenAI Codex generated and reviewed code, declarations, fixtures and documentation. Apollo's advisor and native callers/judges assisted design and evaluation. Raw evidence is retained for independent review. No personal portfolio data was used.
