# Reviewer guide

This is a private review artifact, not a public deployment. Start with the [README](../README.md), then follow this five-minute path:

1. Read the [two-page design note](design.pdf) ([Markdown](design.md)); see the [architecture diagram](architecture.md) and [results scorecard](results.md).
2. Inspect one [changing-evidence demo](adaptation-results.md): stale quote → blocked receipt → trusted refresh → one $100 reservation → retries add nothing.
3. Check the [Apollo declarations](../ai-news-desk/bundle/src), [transactional ledger](../desk/ledger.py), and [raw evidence index](../evidence/README.md).

| If you want to verify… | Open… |
|---|---|
| Final Apollo pass and retained exploratory failures | [Evaluation results](evaluation-results.md) and [native traces](../ai-news-desk/tmp/) |
| Actual ledger writes and changing-evidence assertions | [Adaptation evidence](../evidence/adaptation-summary.json) |
| Hypothetical returns, losing validation, and assumptions | [Profitability](profitability-results.md), [quant comparison](quant-experiment-results.md), and their linked raw data |
| Local invariants and live CLI delivery | [Tests](../tests/), [test output](../evidence/local-tests.txt), and [worker evidence](../evidence/README.md) |

Run `make check` for offline verification; see the [runbook](runbook.md) for service, Apollo, worker, and packaging commands.

**Limits to keep in view:** No real orders, fills, personal portfolio data, or live market quotes. The profitable three-event replay is conditional and retrospective; the larger validation period loses money. Generic-request and same-thread recovery failures remain in the evidence. The supported worker sends an explicit outcome request and uses a new processing attempt after a trusted update. Stable hosting and live Events API verification remain open. The owner confirmed sharing Apollo access with Jessica on December 3; recipient-side access has not been independently tested. GitHub access is separate.
