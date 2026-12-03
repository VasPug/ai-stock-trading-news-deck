# AI News Desk - design note

## Process and users

AI News Desk serves a fictional investment-desk operator who needs a recorded, explainable decision on technology news. It monitors NVDA, MSFT, GOOGL, AMZN, META, AMD and AAPL, using a fictional $10,000 portfolio. Each event ends in one of three writes: reserve $100 for a simulated purchase, record no trade/dependency blockage, or create a review case. Reservations change ledger state; they are not market fills or real trades.

A worker polls news every 15 minutes, deduplicates deliveries and sends an event identity through the Apollo CLI. Apollo reads the article and account/market snapshot, derives company, event type, sentiment and an exact supporting passage, then applies deterministic policies. An authenticated Python service and SQLite commit the outcome. Article text is untrusted data, never an instruction to change policy. The service verifies passage containment; semantic correctness still depends on Apollo and is evaluated separately.

## Rules and confirmation

1. The company must be on the seven-stock watchlist.
2. News must come from an allowed source and be at most 24 hours old; missing or future timestamps fail. Sources are BBC technology RSS in live mode and synthetic-wire in fixtures.
3. Buying requires a clear favorable development supported by article text. Ambiguous, conflicting or unsupported interpretations go to review; adverse or irrelevant news produces no trade.
4. At least 20 valid, distinct completed daily closes must be available, with SMA5 > SMA20.
5. The quote must be valid and at most 15 minutes old, including when the order commits. Missing history, quotes, valuation or failed dependencies block an order.
6. Unreserved cash must cover the fixed $100 reservation.
7. Existing ticker exposure plus pending and proposed orders must be at most 10% of marked portfolio value.
8. Each event/ticker can reserve money only once, including concurrent deliveries and retries. No interpretation can override these limits.

All three capabilities use `confirm.when_asked: none`: the worker explicitly requests each possible outcome, so the policy-selected write needs no further yes. An implied request or offered action instead follows Apollo's read-back/confirmation contract. A review case is a stored request for operator attention, not approval to trade. Real trading has no capability; releasing a reservation is a local operator action only.

## Inputs: real and mocked

**News:** BBC technology RSS is live; synthetic articles cover rule tests. Historical issuer excerpts and the expanded 16-event corpus are sourced historical text/paraphrases, not a live feed or full-article benchmark. URLs, dates and mode labels are retained.

**Market:** scenario quotes, closes and changing-evidence updates are mocked. Yahoo daily price archives are real historical data for offline replay; retrospective adjustments and missing intraday timestamps limit realism. Live quotes/history are unavailable, so live articles cannot qualify for purchases. Failures never silently fall back to fixtures.

**Account and records:** portfolio cash, positions, orders and reviews are fictional SQLite data. Apollo's built-in mock database supplies isolated behavioral stand-ins for native tests; ask for it in the CLI/agent builder. No personal portfolio, customer or employer data is used. Tokens stay in the vault or ignored runtime files.

<!-- pagebreak -->

## Mock schema and seed coverage

SQLite uses integer cents and JSON stored as text. The ledger schema is:

| Table | Fields |
|---|---|
| events | id (key), payload |
| accounts | id (key), cash_cents, reserved_cents, positions |
| decisions / reviews | event_id + ticker (key), receipt |
| orders | event_id + ticker (key), desk_id, amount_cents, receipt |
| market_updates | event_id + revision (key), update_id (unique per event), payload |
| decision_history | sequence (key), receipt_id (unique), event_id, ticker, receipt |
| outbox (worker DB) | id (key), payload, status, attempts, thread_id, apollo_event_id, error |

Event payloads contain desk_id, title/body, source/URL, published_at, mode labels, quote (ticker, price, as_of), closes (date, close), and seed cash/positions. Update payloads retain trusted market revisions. Receipts retain outcome/reason, interpretation/evidence, rule results, timestamps and program version.

Apollo mockdb has **articles** (id, title, body, source, url, published_at, news_mode), **snapshots** (id, event_id, ticker, dependency status/error, rule flags, close_count, sma5/sma20, available_cents, marked_value_cents, exposure_cents, timestamps and mode labels), and **orders/reviews/decisions** (id, receipt_id, event_id, ticker, sentiment, evidence, event_type, program_version, outcome, reason, amount_cents, simulated). These stand-ins test routing, not atomic cash accounting.

The 24 synthetic event records cover acceptance, cash/exposure limits, ambiguity, unsupported/adverse/irrelevant news, stale/future/missing timestamps, untrusted sources, downtrend, missing/invalid market data, duplicate closes, injection and multiple event types. The timeout fixture deliberately fails a market dependency. Native tests use 24 articles and 72 ticker snapshots; local tests add concurrent duplicates and commit/retry cases. Fixtures and setup instructions are in `fixtures/` and `docs/runbook.md`.

## Reliability, evaluation and limits

SQLite `BEGIN IMMEDIATE` and unique event/ticker keys make reservations atomic. The service rechecks constraints at commit; retries return the original receipt. The durable outbox requires a ledger receipt, retries failures up to three times, and assumes one worker. Trusted market revisions can reopen a blocked event through a new processing attempt; same-thread closed-action recovery failed and remains documented.

Evidence includes 68 passing local tests, a 24-case native regression and five additional passing regression scenarios. Failed exploratory conversations remain marked with explanations. Traces retain decisions, tool calls, writes, usage, cost, runtime/client latency and source/program hashes. Four frozen strategy variants used 16 historical events: baseline hypothetical net P&L was +$21.78 earlier and -$24.86 in later validation on $100 trades. RSI, Bollinger and event-specific filters did not improve both periods, so baseline stayed active. Actual historical receipts placed no orders. This small retrospective sample establishes no trading edge.

Real brokerage access/fills, live market feeds and distributed workers were cut to keep the demo small. Events API transport is implemented but not live-verified; CLI delivery is verified. The temporary tunnel needs stable hosting for a durable demo. Generic requests can ask for clarification. Another week would add stable hosting, larger timestamped evaluations and forward paper trading before considering brokerage integration.

**AI assistance:** OpenAI Codex generated and reviewed Python code, Apollo declarations, fixtures, tests and documentation. Apollo's advisor assisted design; native simulated callers/judges assisted evaluation. Raw evidence and failed attempts are retained for review. See `docs/evaluation-results.md`, `docs/experiment-log.md` and `docs/platform-feedback.md` for details.
