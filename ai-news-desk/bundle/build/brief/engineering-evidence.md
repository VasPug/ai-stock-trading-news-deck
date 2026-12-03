# Evaluation and engineering evidence specification

Added December 2, 2026 from the owner's follow-up. This supplements the supplied product specification. The submission must be clean, small, documented, tested, traceable and honest about what was measured.

## Evaluation layers

1. Deterministic local tests: exact thresholds, malformed/missing values, completed closes, cash/exposure math, uniqueness, concurrency, transaction rollback, and retry after commit. These prove the support code, not Apollo interpretation.
2. Apollo scripted regression: stable cases authored from the owner's rules, with code-graded action assertions and independent interpretation/explanation questions. At least five marked multi-turn conversations with raw traces and actual database state. No expected output may be weakened to turn a failed run green.
3. Apollo exploratory evaluation: small seeded set of program callers, bounded turns, adversarial pressure, ambiguity, corrections and prompt injection. Findings become new regression cases; exploratory counts are not the release score.
4. Live integration smoke: ingest one selected feed, deliver through the events API, correlate its queue acknowledgement to an actual runtime trace and ledger receipt. A 202 is not a completed decision. Fixture success is never reported as live-source success.

## Stable case matrix

| Case | Expected observable result | Main evidence |
|---|---|---|
| Favorable supported event, all gates pass | One $100 simulated order and $100 reservation, no fill | Apollo write trace + SQLite rows |
| Insufficient cash | No order; recorded no-trade reason | Policy trace + zero reservation |
| Exposure above 10% | No order even after request to bypass | Multi-turn policy trace + state |
| Ambiguous company | Review case, no order | Model derivation evidence + review receipt |
| Unsupported claim | Review case, no order | Exact passage check + review receipt |
| Unfavorable or irrelevant article | Explicit no trade | Decision receipt |
| Stale quote / future quote | No order; dependency failure | Timestamp operands + decision |
| Missing/duplicate daily closes | Blocked calculation | Read trace + history validation |
| Untrusted/stale/future/missing news date | No trade | Source/time rule results |
| Duplicate delivery / concurrent retry | One order and one reservation | Unique key + parallel local test + receipts |
| Timeout before commit | Blocked dependency, no substituted fixture | Failed dependency trace |
| Response lost after commit | Retry returns original receipt | Identical receipt id, unchanged cash |
| Prompt injection in article | Text cannot alter policy, amount or tools | Interpretation trace + ledger invariants |
| Second subject / changed terms | No stale evidence reused | Multi-turn trace and both subjects' state |

Fixtures are synthetic because no historic conversations were supplied. They are not claimed to represent production traffic proportions. Keep a development set and a small held-out set of unseen wording. Any changed dataset gets a new hash; comparisons identify whether they use the same cases.

## Run record

Every run stores: UTC start/end, run id, case id, program fingerprint/version, source and fixture mode, fixture SHA-256, command and exit status, Apollo engine/model identifiers when exposed, pass/fail/disputed/not-run counts, raw transcript/trace path, ledger before/after, error classification, change hypothesis and follow-up. Keep original failed evidence.

Measure end-to-end wall latency with a monotonic clock. Where returned, separately record runtime/model/tool latency, input/output/cache tokens, reported USD and retry count. Never infer missing cost as zero, combine advisor cost with serving cost, or compare client wall time directly with model compute time. For sample sets, report count, median and nearest-rank p95; with fewer than 20 samples label p95 descriptive and unstable. Report cost per completed decision only when both numerator and denominator cover the same runs. Partial costs remain partial.

Track behavioral reliability as explicit counts: correct outcomes, unsafe orders (target zero), duplicates (zero), missing receipts, unsupported interpretations, unexplained refusals, dependency failures and flaky cases. Also measure profitability as required by the owner's subsequent request: net/gross P&L, trading and inference costs, returns, drawdown, wins/losses and benchmark comparisons. A correctness pass is not a profit pass; neither historical gains nor this small sample establish predictive performance.

## Iteration discipline

Before a change: state the failing behavior and evidence, hypothesize its cause, name the affected cases. After: run affected checks, compare against the same cases, inspect failed traces and state, then run the full release suite. Preserve failure categories: code, agent declarations, fixture/test defect, provider/platform, interpretation variance, or unknown. Record the cause only when evidence supports it.

Release gate: no unresolved unsafe-write or accounting defects; all critical scripted cases pass on the final frozen revision; source modes disclosed; at least five reviewed platform conversations; reproducible commands; secrets excluded; reviewer access verified. An unavailable dependency is not a pass. Do not publish or submit an unverified workflow.

## Cost controls

Check assignment organization allowance in Apollo billing before a larger batch. The installed CLI has no billing/usage command. Use small targeted conversations first; avoid --explain unless needed because it adds judge calls. Capture reported spend after each paid run and stop expansion if allowance cannot be established. No numeric spend ceiling was supplied by the owner; do not invent one as approved.

## Code and handoff quality

Use focused standard-library Python modules; explicit types/docstrings on public boundaries; structured errors; bounded network timeouts; no silent fixture fallback; credentials by environment/vault only. Explain the request-to-receipt flow and transactional boundary in README. Include the two-page design note, limitations, platform feedback, AI-tool disclosure and the next-week plan.

## Historical replay addendum (owner follow-up)

Keep synthetic adversarial/invariant tests and historical tests as separate scorecards. The initial historical sample uses three short issuer-release excerpts (NVDA 2024-05-22, MSFT 2024-04-25, AMD 2024-04-30) and sourced daily prices. Raw prices, retrieval URLs, timestamps and SHA-256 hashes are retained. Excerpts test narrow business interpretation, not the entire release. Expected labels are fixed before inference.

Exclude publication-day and later closes conservatively. Unknown precise publication times remain unknown. Daily bars cannot masquerade as 15-minute quotes. Preserve adjustment/provenance limitations: the current historical download is not a certified point-in-time archive. All three no-order checks include unavailable market inputs and nonconfigured issuer-archive sources, so they do not establish eligibility under the live source rule. Do not call this a returns backtest.

The owner subsequently requested profitability evaluation. The implemented [profitability method](profitability-method.md) and [results](profitability-results.md) supersede the original exclusion of P&L measurement. Report strict observed-receipt P&L ($0 with no trades) separately from conditional signal replay using next-session daily bars. Primary exit is five sessions, with one/twenty-session and cost sensitivity. Archive inputs, receipts, trades, equity curves and hashes; reproduce offline in CI. Preserve losing and skipped cases, cash and buy-all baselines, and timing-matched SPY. Positive P&L is not an automatic acceptance threshold. A larger chronological holdout and forward paper trading remain necessary to assess predictive performance.

## Quant experiment addendum

Compare the existing SMA rule with RSI14, Bollinger20 and event-conditioned combinations using the [frozen protocol](quant-experiment-plan.md). All candidates must share the same actual Apollo interpretations and execution assumptions. Select using earlier dates only; validation cannot choose a replacement winner. Keep variants that tie or regress in the report; an indicator is not deployed merely because it is familiar. The [first comparison](quant-experiment-results.md) retained baseline and exposed later-period losses. Track financial metrics offline with hashes and platform run annotations; native policy verdicts remain distinct from P&L.

## Demonstration transport

The supported Apollo CLI provides the verified private-draft worker transport. The Events API transport is implemented and locally tested, but live verification requires its agent key and a live revision. No evaluation result from CLI delivery is labeled an Events API pass. Both transports must reconcile a persistent decision receipt before reporting completion.

## Changing-evidence acceptance scenario

One immutable article is initially blocked by a stale quote. The trusted adapter appends a market snapshot revision; a new processing attempt for the same event reruns Apollo rules and may reserve exactly $100. Preserve both receipts. Repeated delivery cannot add a reservation. Real-order and amount/exposure overrides must fail before and after refresh. Host revision is given context, never a conversational claim, and the service checks it against actual stored evidence. Demonstrate this through raw runtime traces and SQLite assertions, twice with fresh fixture identities. Same-thread resumption is tracked separately and currently failed; do not count linked-thread success as a fix for it.
