# Evidence index

Raw evidence is intentionally retained, including failures. Start with the summarized results; avoid treating a successful CLI exit as a passed behavior test.

| Review question | Read |
|---|---|
| What passed on the final Apollo program? | [Evaluation results](../docs/evaluation-results.md), [native final status](adaptation-regression-final-status.json) |
| Does new evidence change the decision safely? | [Adaptation results](../docs/adaptation-results.md), [machine-readable attempts](adaptation-summary.json) |
| What did Apollo actually say and do? | [Downloaded native conversations](../ai-news-desk/tmp/), `adaptation-*/` raw turn JSON and transcripts |
| Were reservations actually persisted? | Adaptation `turns.json` histories/account snapshots, [live ledger sample](live-ledger.json) |
| What did it cost and how long did it take? | Native status `spend`/`timing`, raw trace `usage`/`took_ms`, [live metrics](live-metrics.json), capture `metrics.json` |
| Are the local invariants tested? | [Latest local output](local-tests.txt), [tests](../tests/) |
| What changed during development? | [Improvement log](../docs/improvement-log.md), retained `*-before.txt`/`*-after.txt` and failed responses |
| What data supports the historical checks? | [Historical results](historical-results.json), [sourced fixtures](../fixtures/historical/) |
| Did the signal make hypothetical money? | [Profitability results](../docs/profitability-results.md), [method](../docs/profitability-method.md), [trades/equity/costs/hashes](profitability-results.json), [outcome prices](../fixtures/profitability/) |
| Did more indicators improve the baseline? | [Comparison](../docs/quant-experiment-results.md), [experiment log](../docs/experiment-log.md), [complete experiment evidence](experiments/quant-v1/) |
| Which source files were packaged? | [Source hashes](submission-source-hashes.json) |

The `ai-news-desk/tmp/` name comes from Apollo's download convention; those files are deliberate review artifacts, not disposable caches. Native sandbox writes prove routing. Separate SQLite and HTTP tests prove transaction behavior. Old run counts, versions and timings remain historical snapshots rather than being rewritten after fixes.

Live worker captures can grow while a local worker is running; repository commits are fixed evidence snapshots. Known credential values are checked before packaging/pushing, but the scan is not a claim of universal secret detection.

Committed worker samples remain versioned. New background `evidence/worker/*.json` captures are ignored by Git; explicitly select a redacted sample with `git add -f` when updating the review evidence.
