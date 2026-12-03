# Design note — AI News Desk

## Problem and scope

Demonstrate an autonomous news-to-decision workflow with three consequential, reversible fictional actions: reserve $100 for a simulated purchase, record no trade/dependency blockage, or create a review case. Evaluate both rule execution and hypothetical profitability. The separate [backtest](profitability-method.md) scores saved signals against forward prices without changing live policy; its three-case sample does not establish predictive performance. Coverage is limited to seven technology stocks and one live RSS feed.

## Architecture

A 15-minute worker retains immutable article excerpts and provider timestamps, deduplicates publisher IDs, then delivers an event identity to Apollo. Article content is read from the authenticated desk service; it never becomes policy. The supported CLI is the verified draft transport. The Events API transport is implemented but awaits live deployment and credential setup.

Apollo derives ticker, event type, attributed sentiment and an exact supporting passage. Deterministic declarations calculate watchlist membership, source allowance, trend, available cash and exposure admission from trusted inputs. Policies admit exactly the corresponding write. The worker's explicit message requests each possible outcome, allowing the runtime to perform the selected write without human confirmation. Generic conversational requests can still ask for clarification; the exploratory failure is preserved.

A small standard-library Python service supplies news, market and fictional account snapshots. SQLite `BEGIN IMMEDIATE`, integer cents and unique `(event_id,ticker)` keys jointly serialize accepted orders and cash reservations. At commit, the service independently recomputes freshness, valuation, cash, exposure and supporting-text containment. An acknowledged receipt includes program version, interpretation, evidence, source and timing/rule snapshots. A retry returns that receipt. No market fill is invented. Local operator undo releases cash and keeps a terminal tombstone.

## Trust and failure boundaries

The configured live source is BBC technology RSS. Missing/future dates fail admission. Missing live market data stays unavailable. The 24 synthetic scenarios and three historical excerpts retain explicit mode labels. Historical daily closes cannot satisfy a fresh-quote requirement. Publication dates are not expanded into invented release timestamps. Only pre-publication-day prices enter replay inputs; currently retrieved price series may have retrospective corporate-action adjustments.

Apollo owns semantic interpretation; the backend checks that evidence is a real article substring, not whether a language model interpreted it correctly. That residual risk is measured by interpretation and injection evaluations. Monetary and data-admission checks do not depend on generated prose. HTTP requires a bearer secret, bounds request size and logs metadata rather than credentials or article bodies.

The durable outbox separates a transport acknowledgement from a ledger decision. Delivery errors and missing receipts are retried, bounded to three attempts. A timeout after a committed write is safe because the ledger is idempotent. One worker per outbox is assumed. Restart recovery is supported; distributed worker claiming is deferred.

## Evaluation and tradeoffs

Local tests cover exact boundaries, concurrent duplicates and different-event exposure races, commit-time staleness, malformed data, authenticated HTTP, feed parsing and outbox state. Native Apollo regression runs 24 three-turn conversations, inspecting writes and sandbox state. Five exploratory conversations intentionally expose unscripted routing limitations. Direct runtime traces and actual SQLite receipts prove the service integration. Three dated issuer excerpts paired with real daily data provide a narrow historical replay, not an unbiased strategy evaluation.

Apollo mockdb provides conversation isolation but its documented interface does not establish atomic shared cash reservations. It is therefore used for routing tests; SQLite is the transaction authority. This adds a small hosted component but makes concurrency claims testable. A temporary HTTPS tunnel accelerates development; stable private hosting is required for a durable submission demo.

Evidence records source/program hashes, scenario versions, thread IDs, platform/runtime information, writes, model usage, reported cost and latency. Unknown metrics remain null. Runtime latency is separated from CLI/network and evaluation overhead. Failed attempts stay in the improvement log; no evaluation result is overwritten to make a release look green. A private draft is reviewable now; general conversational autonomy and live Events API delivery remain outside the demonstrated release scope.

Market updates are append-only revisions supplied by a trusted adapter. Apollo receives the revision as refreshable host context and keys its snapshot lookup and action attempt by it. The order uniqueness key remains event/ticker. A newer revision may reopen a dependency-blocked decision, while prior receipts remain in an append-only history. Recovery is demonstrated with a new processing attempt linked to the same event; same-thread closed-action resumption failed and is explicitly outside the demonstrated behavior.
