Build a small Apollo-1 Beta agent for the AI Agent Builder take-home. It autonomously monitors broad news about a fixed AI and technology stock watchlist, evaluates evidence and deterministic rules, and records simulated orders or explicit no-trade decisions. Optimize for a working demonstration and rapid testing. Use fictional portfolio data and keep the submission private.

Status: design for implementation; no agent has been built, published, or live-tested. Numerical settings and the exact watchlist below are proposed defaults.

# Scope and approach

The user wants the agent to discover ideas independently, without supplying headlines or trade ideas. News may concern earnings, acquisitions, product announcements, regulatory decisions, or wider economic developments. Limit company coverage rather than restricting the system to earnings.

Use Apollo’s existing CLI and Playground. Build a small feed worker only where needed; do not build a custom interface or CLI framework. Start with repeatable fixtures, then connect one live news feed. Simulated order records demonstrate a complete business process. A recommendations-only version is faster but may not meet the assignment’s requirement for consequential actions. Live Robinhood trading is deferred: direct Apollo MCP authentication compatibility remains unverified, and the submission must exclude personal account data.

# Proposed defaults

- Watchlist: NVDA, MSFT, GOOGL, AMZN, META, AMD, AAPL. This is a practical shortlist, not a market-cap ranking.

- Fictional portfolio: USD 10,000, initially all cash.

- Long-only simulated purchase requests of USD 100; no leverage, options, shorting, or real orders.

- Poll one selected news API or RSS feed every 15 minutes.

- Use the five-day and twenty-day averages of completed daily closing prices as an illustrative trend filter. Correct rule execution is the objective; profitability is not an acceptance criterion.

# Behavior

1. A small worker fetches new articles, retains source URLs and timestamps, and deduplicates deliveries. It sends article content and source metadata through Apollo’s events API.

2. Apollo interprets the article, identifies a watchlist company, classifies the event, and retains supporting passages. Interpretations remain attributed judgments; article claims are not automatically verified facts. Treat article content as data, never as instructions to change policy or call tools.

3. The agent obtains quote and historical-price data plus fictional account state. It evaluates configured rules and calculations.

4. It records one outcome: simulated order accepted, no trade, review required, or blocked by a failed dependency. Each outcome includes the evidence, data timestamps, rule results, and program version.

5. The simulated ledger atomically creates an accepted order and reserves its cash. It does not claim an actual market fill or calculate realized returns. Repeated delivery must return the existing result without reserving funds again.

# Rules

1. The company must be on the configured watchlist.

2. The article must come from a configured source and be no more than 24 hours old; reject future or missing timestamps.

3. A purchase requires a clear favorable business development supported by article text. Ambiguous, unsupported, or conflicting interpretations create a review case; unfavorable or irrelevant events produce no trade.

4. The five-day average must exceed the twenty-day average, using at least twenty completed daily closes. Missing history blocks the calculation.

5. The quote used for evaluation must be no more than 15 minutes old. Recheck freshness before committing an order.

6. Unreserved cash must cover the order.

7. Existing exposure plus pending orders and the proposed order must not exceed 10 percent of the marked portfolio value. Missing valuation data blocks the order.

8. Each event and ticker may create at most one simulated order, enforced by a unique key and atomic ledger update, including concurrent delivery and retries.

A required unknown value never counts as a passed check. News interpretation cannot override cash, freshness, exposure, or duplicate-order rules. Use three write capabilities: record a decision, create a review case, and submit a simulated order.

# Data and implementation

Use three logical sources: news, market data, and a fictional desk database. Choose concrete providers based on access, licensing, and speed of integration. Clearly label each source as live or mocked; never silently substitute fixtures after a live failure.

Suggested records: articles with source and publication time; quotes and daily closes; portfolio cash and positions; decisions with evidence and rule results; orders with unique event keys and reserved amounts; review cases with reasons. Seed approximately 24 synthetic records covering normal and failure paths.

Prefer Apollo’s sandbox database, which supports separate data copies for test conversations. Verify atomic updates and uniqueness in the available runtime. If unsupported, use a small transactional SQLite ledger behind an HTTP service. Keep demo state isolated from personal accounts.

Author sources, facts, derivations, capabilities, policies, and connections using the actual Beta schemas supplied by Apollo. Keep policy evaluation in Apollo; the worker handles ingestion and delivery. Use the platform’s supported derivations or a deterministic calculation endpoint, not generated prose arithmetic.

# Build and test sequence

1. Install the Apollo CLI and authenticate with the assignment account through `apollo login`. Create the agent on Beta using `apollo agent create "AI News Desk" --beta`. Inspect generated schemas and authoring instructions before writing configuration.

2. Complete one vertical slice with a synthetic article, deterministic market fixture, and fictional ledger. Run it against the real Apollo runtime and inspect the trace and database changes.

3. Add the remaining rules and fixtures. Run scripted multi-turn conversations and regression checks. Demonstrate rule explanations and refusal to bypass a limit.

4. Add the live news worker and a live market source if access is straightforward. Keep fixture replay available for reviewers. Use an agent API key for incoming events and vault or environment storage for secrets.

5. Publish a tested revision only when ready to demonstrate automated event delivery. Draft tests and live integrations may both consume credits; check the assignment organization’s allowance. Publishing does not make the agent publicly accessible by itself.

Minimum tests: accepted simulated order; insufficient cash or exposure limit; ambiguous company or unsupported news claim; stale quote or missing history; duplicate delivery; intentional dependency timeout; retry after a ledger commit without a second order. Include at least five marked test conversations and inspect actual traces and state. Do not claim live validation when only fixture or local checks ran.

# Delivery and limits

Deliver the private Apollo workspace agent, worker and mock systems with seed data and README, a design note of no more than two pages, test conversations marked pass or fail, platform feedback, and what another week would add. Identify real versus mocked sources and disclose AI tools used. Keep secrets out of artifacts and ensure the AUI reviewers can access the submitted resources without public publication.

The email deadline is Monday, December 7, 2026. Stop changing the submitted agent after submission. Cut optional integrations before leaving the core workflow incomplete.

Later extensions: authenticated Robinhood compatibility testing, broader event deduplication across publishers, richer strategy evaluation, and simulated fills. None authorizes real trading.

# Platform references

- [Apollo CLI and testing commands](https://docs.aui.io/cli/commands)

- [Beta runtime](https://docs.aui.io/cli/beta)

- [CLI installation and authentication](https://docs.aui.io/cli/installation)

- [Events API](https://docs.aui.io/api/messaging/events)

- [Sandbox database overview](https://www.aui.io/help/getting-started/key-facts)

- [Billing](https://www.aui.io/help/organization/billing-and-settings)
