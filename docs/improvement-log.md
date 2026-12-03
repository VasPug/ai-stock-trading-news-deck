# Improvement log

Append observations; retain failed runs. This records measured development, not a reconstructed success story.

## Quant candidates — December 2, 2026

Added RSI14, Bollinger20 and event-dependent research rules under a protocol committed before return calculations. Compared four variants on 16 sourced summaries interpreted once by Apollo; nine earlier events select, seven later validate. [Full experiment history](experiment-log.md) retains every candidate and all source/code hashes.

Baseline earned +$21.7779 earlier but lost $24.8645 later. RSI reduced earlier profit by $0.4885 and tied later; Bollinger and event-confirmation tied earlier and worsened later profit by $0.9383. No new rule was promoted. The later loss is retained prominently; the earlier three-event positive result did not generalize to this small expansion.

Sixteen capture calls reported $0.037374484. Five existing Apollo event-routing scenarios passed in `reg-d285b37d50af`, at $0.03747949 reported run cost, and carry an external experiment annotation. The private draft remains v0.3; research results are synced to its build bundle without changing the live branch. Independent review found and verified a timeout-evidence fix; historical successful captures were preserved.

## Profitability evaluation — December 2, 2026

The owner identified a missing evaluation dimension: rule correctness alone did not answer whether the signal made money. Added a separate offline historical P&L engine and [scorecard](profitability-results.md), without changing Apollo's live policy or original receipts. Method, entry/exit assumptions and costs were documented before inspecting forward returns. No new model calls or tuned labels were used.

| Experiment | Measurement | Result / next step |
|---|---|---|
| Primary five-session conditional signal replay | $100 notional, next-session open, 10bps + $0.01 each side | One NVDA trade: +$8.0672 net trading P&L (+8.0672% deployed; +0.0807% of initial $10,000). After the three original inference calls: +$8.0598. Actual retained receipts: no trades, $0 trading P&L, −$0.007437064 after inference. |
| Baselines and missed opportunities | Same dates, notional, exits and trading costs | Selected-date SPY −$2.1579. Buying all three event tickers +$8.4164. Rejected AMD would have earned +$4.0388; rejected MSFT would have lost $3.6896. Do not hide missed winners. |
| Holding/cost sensitivity | One, five and twenty sessions; zero/base/stress costs | All retained in JSON and Markdown; five sessions remains primary, not whichever return is largest. Three chosen events are not evidence of investment edge. |
| Initial arithmetic integration | Fractional quantities in multiple baseline trades | Decimal associativity produced a $4.95e-24 cash reconciliation difference. Added full-archive regression and an explicit $1e-18 reconciliation tolerance; no cent-scale discrepancy accepted. |
| Independent review | Remove entry or interior dated price bar | Review found silent date shifting. Shared SPY session calendar now makes missing required ticker sessions fail. Red/green evidence retained; follow-up reviewer confirmed fix with no remaining blocker. |
| Verification | Full suite, formatting/lint, offline regenerated evidence | 54 tests pass, including 12 profitability tests. Initial sandbox run blocked seven existing HTTP socket tests; rerun with local socket permission passed. `make check` now checks report reproducibility. |

Next: a larger predeclared chronological sample and unseen forward paper trading, executable quotes, dividend handling and realistic execution costs. Infrastructure/data costs remain unmeasured; these results are hypothetical price returns.

| Date | Revision / experiment | Hypothesis or change | Evidence | Result / next step |
|---|---|---|---|---|
| 2026-12-02 | Empty Beta baseline v0.1 | Verify supported authoring surface | `apollo validate`: valid, zero findings; runtime 0.11.24 | Structural baseline only; no behavior implemented |
| 2026-12-02 | Architecture advisor | Mock database may not support atomic shared reservations | Advisor confirmed documented interface lacks multi-record transactions and shared portfolio semantics | Use SQLite transaction fallback; no claims about mockdb internals |
| 2026-12-02 | Local ledger first run | Transactions enforce duplicate and concurrent limits | 11 test methods: 10 passed, one fixture subcase failed | Exposure fixture sat exactly on permitted boundary; correct fixture to exceed 10%, preserve boundary as a separate case |
| 2026-12-02 | Evaluation specification | Add trace, cost, latency and revision evidence before expanding features | Owner's follow-up; evaluation-spec.md | Platform suite authored before behavior tuning; platform results still pending |

## Changes awaiting measurement

- Apollo interpretation accuracy and injection resistance.
- End-to-end event delivery and persistent receipt correlation.
- Runtime latency distribution and cost per completed decision.
- Platform repeatability, held-out wording and full regression verdict.
| 2026-12-02 | First vertical slice | Explicitly request the three possible writes; let Apollo policies admit exactly one | vertical-slice-01 raw trace + vertical-slice-ledger.json | One acknowledged simulated order; 10,000 cents reserved; no fill |
| 2026-12-02 | Native regression setup | Use external isolated fictional ledger directly in regress | native-regression-01 API_422 outside_the_sandbox | Not run. Native runner requires Apollo mockdb stand-ins; add them and keep external transaction tests separate |

| Date | Revision / experiment | Hypothesis or change | Evidence | Result / next step |
|---|---|---|---|---|
| 2026-12-02 | Trace metrics correction | Read actual metered cost rather than missing generic `total.usd` | `tests/test_evidence.py`, raw baseline trace | Corrected parser; retain earlier null captures and regenerate report from raw evidence |
| 2026-12-02 | Exploratory eval-4d43f131d82a | Generic worker wording will route autonomously | Five native conversations; all reported failed | Generic wording triggers clarification. Accepted retry grading conflicts; timeout expected result misdescribes fixture. Preserve failures; use explicit worker contract |
| 2026-12-02 | Regression reg-62b77713f04a | Explicit outcome requests plus policy gates write exactly the expected result | 24 three-turn conversations with code-graded writes and stored state | 24 passed, zero failed or unrun; cost $0.195981 |
| 2026-12-02 | Commit payload hardening | Changed amount/simulation flags should be refused, not normalized | `order-term-test-before.txt` then `order-term-test-after.txt` | Found ignored request fields; added guard; both override cases now refuse with no reservation |
| 2026-12-02 | Historical sample | Sourced excerpts and strictly earlier closes support narrow replay | `historical-results.json`, three raw Apollo captures | Three passed company/direction/no-order checks; no intraday/returns claim |
| 2026-12-02 | Live CLI delivery | Existing CLI authentication can run the private draft autonomously | `live-cli-worker.json`, `evidence/worker/` | 21 RSS items ingested, three delivered, three receipt-confirmed decisions; zero delivery failures |
| 2026-12-02 | Shared event routing | Live events must use one shared ledger despite per-thread fixture isolation | `test_ingested_news_is_shared_across_conversations` | Live/archive events use shared storage; only synthetic fixture IDs are session-isolated |
| 2026-12-02 | Missing-receipt recovery | A queue ack must not strand an event indefinitely | `ack-timeout-test-before.txt` then `ack-timeout-test-after.txt` | Retry after 15 minutes without receipt; exhaust after three attempts |

Historical and initial live samples are small and curated. They are evidence of bounded behavior, not population accuracy estimates. Source and suite revisions are retained alongside each native run.

Final local verification: 32 test methods passed; Ruff 0.17.6 checks and formatting passed. Malformed JSON objects and non-text evidence now return explicit refusals/errors. Six live CLI deliveries have matching ledger receipts and retained traces.

## Changing-evidence completion (2026-12-02)

- The first same-thread replay failed because source data remained cached. Added a trusted, refreshable host revision to the source key.
- A given-fact default failed validation; removed it and required the host to supply revision zero explicitly. No conversation ran for that setup failure.
- Fresh data then landed and eligibility recomputed, but the closed action stayed refused. Revision-bound action identity and an explicit new-attempt message did not resolve same-thread resumption. All failed traces remain.
- Used the existing worker retry pattern: a new processing attempt for the same event after the trusted update. Two fresh five-turn runs passed all six state assertions, with exactly one reservation each and both receipts retained. This does not turn same-thread failures into passes.
- Final native regression `reg-0ffd80685b59`: 24 passed, zero failed. Final exploratory `eval-5bd7df938f19`: zero of two passed, due to first-delivery clarification; retained as failed.
- Final local suite: 36 tests passed. Private agent saved as v0.3. See adaptation-results.md for measured cost/latency and raw trace links.

## Pre-GitHub code review (2026-12-02)

Independent review reproduced two backend races: stale non-order revisions could block a newer valid attempt, and failed/exhausted transport states could hide already-committed receipts. Both received failing regression tests before fixes. Shared revision checking and receipt reconciliation across unfinished states resolve them without new runtime dependencies. Added offline Events API contract coverage; retained before/after evidence. The README now leads with a short review path, with setup and raw evidence indexed separately.

The follow-up reviewer confirmed both fixes with 15 focused passing tests. Removed the unused PyYAML dependency; runtime and test execution remain standard-library-only.
