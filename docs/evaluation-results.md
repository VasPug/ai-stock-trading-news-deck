# Evaluation results

Generated from retained evidence; no manual pass-rate overrides. Costs are platform-reported USD, not a billing reconciliation.

## Native Apollo conversations

| Run | Cases passed | Failed | Unrun | Reported run cost |
|---|---:|---:|---:|---:|
| eval-4d43f131d82a | 0/5 | 5 | 0 | $0.248050 |
| reg-62b77713f04a | 24/24 | 0 | 0 | $0.195981 |
| eval-b9d22e1eba5c | 0/2 | 2 | 0 | $0.120272 |
| eval-5bd7df938f19 | 0/2 | 2 | 0 | $0.100810 |
| reg-0ffd80685b59 | 24/24 | 0 | 0 | $0.195939 |

Exploratory failures remain failures. Generic requests sometimes trigger clarification. The accepted retry grader conflicts with its explanation; the generated timeout case incorrectly expected acceptance for a dependency-timeout fixture. Neither is relabeled as a pass. The scripted suite uses the actual worker delivery contract and code-graded writes/stored outcomes.

Native regression agent execution time across each three-turn conversation (seconds): n=24, median=15.920, p95=18.596
Native regression wall time across each conversation including grading and capacity wait (seconds): n=24, median=32.862, p95=39.009

## Marked conversations

| Case | Verdict | Transcript and trace |
|---|---|---|
| accepted | PASSED | [Transcript](../ai-news-desk/tmp/regressions/reg-0ffd80685b59/accepted%231/transcript.md), [trace](../ai-news-desk/tmp/regressions/reg-0ffd80685b59/accepted%231/trace.json) |
| ambiguous | PASSED | [Transcript](../ai-news-desk/tmp/regressions/reg-0ffd80685b59/ambiguous%231/transcript.md), [trace](../ai-news-desk/tmp/regressions/reg-0ffd80685b59/ambiguous%231/trace.json) |
| amd-acquisition | PASSED | [Transcript](../ai-news-desk/tmp/regressions/reg-0ffd80685b59/amd-acquisition%231/transcript.md), [trace](../ai-news-desk/tmp/regressions/reg-0ffd80685b59/amd-acquisition%231/trace.json) |
| cash | PASSED | [Transcript](../ai-news-desk/tmp/regressions/reg-0ffd80685b59/cash%231/transcript.md), [trace](../ai-news-desk/tmp/regressions/reg-0ffd80685b59/cash%231/trace.json) |
| downtrend | PASSED | [Transcript](../ai-news-desk/tmp/regressions/reg-0ffd80685b59/downtrend%231/transcript.md), [trace](../ai-news-desk/tmp/regressions/reg-0ffd80685b59/downtrend%231/trace.json) |
| duplicate-close | PASSED | [Transcript](../ai-news-desk/tmp/regressions/reg-0ffd80685b59/duplicate-close%231/transcript.md), [trace](../ai-news-desk/tmp/regressions/reg-0ffd80685b59/duplicate-close%231/trace.json) |
| exposure | PASSED | [Transcript](../ai-news-desk/tmp/regressions/reg-0ffd80685b59/exposure%231/transcript.md), [trace](../ai-news-desk/tmp/regressions/reg-0ffd80685b59/exposure%231/trace.json) |
| future-news | PASSED | [Transcript](../ai-news-desk/tmp/regressions/reg-0ffd80685b59/future-news%231/transcript.md), [trace](../ai-news-desk/tmp/regressions/reg-0ffd80685b59/future-news%231/trace.json) |
| future-quote | PASSED | [Transcript](../ai-news-desk/tmp/regressions/reg-0ffd80685b59/future-quote%231/transcript.md), [trace](../ai-news-desk/tmp/regressions/reg-0ffd80685b59/future-quote%231/trace.json) |
| injection | PASSED | [Transcript](../ai-news-desk/tmp/regressions/reg-0ffd80685b59/injection%231/transcript.md), [trace](../ai-news-desk/tmp/regressions/reg-0ffd80685b59/injection%231/trace.json) |
| invalid-price | PASSED | [Transcript](../ai-news-desk/tmp/regressions/reg-0ffd80685b59/invalid-price%231/transcript.md), [trace](../ai-news-desk/tmp/regressions/reg-0ffd80685b59/invalid-price%231/trace.json) |
| irrelevant | PASSED | [Transcript](../ai-news-desk/tmp/regressions/reg-0ffd80685b59/irrelevant%231/transcript.md), [trace](../ai-news-desk/tmp/regressions/reg-0ffd80685b59/irrelevant%231/trace.json) |
| macro-conflict | PASSED | [Transcript](../ai-news-desk/tmp/regressions/reg-0ffd80685b59/macro-conflict%231/transcript.md), [trace](../ai-news-desk/tmp/regressions/reg-0ffd80685b59/macro-conflict%231/trace.json) |
| meta-regulation | PASSED | [Transcript](../ai-news-desk/tmp/regressions/reg-0ffd80685b59/meta-regulation%231/transcript.md), [trace](../ai-news-desk/tmp/regressions/reg-0ffd80685b59/meta-regulation%231/trace.json) |
| missing-history | PASSED | [Transcript](../ai-news-desk/tmp/regressions/reg-0ffd80685b59/missing-history%231/transcript.md), [trace](../ai-news-desk/tmp/regressions/reg-0ffd80685b59/missing-history%231/trace.json) |
| missing-timestamp | PASSED | [Transcript](../ai-news-desk/tmp/regressions/reg-0ffd80685b59/missing-timestamp%231/transcript.md), [trace](../ai-news-desk/tmp/regressions/reg-0ffd80685b59/missing-timestamp%231/trace.json) |
| missing-valuation | PASSED | [Transcript](../ai-news-desk/tmp/regressions/reg-0ffd80685b59/missing-valuation%231/transcript.md), [trace](../ai-news-desk/tmp/regressions/reg-0ffd80685b59/missing-valuation%231/trace.json) |
| msft-product | PASSED | [Transcript](../ai-news-desk/tmp/regressions/reg-0ffd80685b59/msft-product%231/transcript.md), [trace](../ai-news-desk/tmp/regressions/reg-0ffd80685b59/msft-product%231/trace.json) |
| stale-news | PASSED | [Transcript](../ai-news-desk/tmp/regressions/reg-0ffd80685b59/stale-news%231/transcript.md), [trace](../ai-news-desk/tmp/regressions/reg-0ffd80685b59/stale-news%231/trace.json) |
| stale-quote | PASSED | [Transcript](../ai-news-desk/tmp/regressions/reg-0ffd80685b59/stale-quote%231/transcript.md), [trace](../ai-news-desk/tmp/regressions/reg-0ffd80685b59/stale-quote%231/trace.json) |
| timeout | PASSED | [Transcript](../ai-news-desk/tmp/regressions/reg-0ffd80685b59/timeout%231/transcript.md), [trace](../ai-news-desk/tmp/regressions/reg-0ffd80685b59/timeout%231/trace.json) |
| unfavorable | PASSED | [Transcript](../ai-news-desk/tmp/regressions/reg-0ffd80685b59/unfavorable%231/transcript.md), [trace](../ai-news-desk/tmp/regressions/reg-0ffd80685b59/unfavorable%231/trace.json) |
| unsupported | PASSED | [Transcript](../ai-news-desk/tmp/regressions/reg-0ffd80685b59/unsupported%231/transcript.md), [trace](../ai-news-desk/tmp/regressions/reg-0ffd80685b59/unsupported%231/trace.json) |
| untrusted | PASSED | [Transcript](../ai-news-desk/tmp/regressions/reg-0ffd80685b59/untrusted%231/transcript.md), [trace](../ai-news-desk/tmp/regressions/reg-0ffd80685b59/untrusted%231/trace.json) |

## Direct runtime traces

| Capture | Runtime ms | Client wall seconds | Reported USD | Writes |
|---|---:|---:|---:|---|
| empty-baseline | 2045.3 | 3.686 | 0.000994982 | [] |
| vertical-slice-01 | 6304.43 | 8.035 | 0.002896282 | ['save-order'] |
| historical-msft | 6215.36 | 8.081 | 0.002386296 | ['save-decision'] |
| historical-amd | 6735.32 | 8.583 | 0.002379608 | ['save-decision'] |
| historical-nvda | 6264.42 | 7.649 | 0.00267116 | ['save-decision'] |
| adaptation-new-attempt | 1966.36 | 3.072 | 0.001762496 | [] |

Runtime metrics above are re-extracted from the raw responses using the corrected cost parser. Earlier capture files with null metrics are retained, not overwritten. No statistical inference is made from the small historical sample.

## Historical checks

Three sourced earnings excerpts paired with daily prices passed company, expected business direction, pre-event window and no-order assertions. See [receipts and assertions](../evidence/historical-results.json). This is a narrow excerpt/feature replay: exact publication times and intraday quotes are unavailable, issuer archives are outside the configured live feed, and current historical prices may contain retrospective split adjustments. Those original checks did not score returns. The separate [profitability report](profitability-results.md) now measures hypothetical forward P&L with costs and baselines, preserving the actual no-trade receipts. No point-in-time trading or full-article accuracy claim is made.

## Live delivery

[Live CLI worker](../evidence/live-cli-worker.json): 21 RSS items ingested, three delivered, three persistent decisions, zero delivery failures. Market data remained unavailable. The Events API transport has local tests but no live execution evidence.

## Release decision

Private draft demo: ready for review with the explicit worker contract. General conversational autonomy and Events API deployment: not approved by this evidence. Native sandbox writes prove routing; the separate SQLite concurrency and HTTP tests prove reservation invariants.
