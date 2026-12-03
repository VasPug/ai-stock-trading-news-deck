# Submission guide

Start with README.md and the [two-page design note](design.pdf) ([Markdown source](design.md)). The note includes the rules, confirmation behavior, real/mocked sources, database fields, seed coverage, scope cuts and AI-tool disclosure. The ZIP is a private review artifact, not a public deployment or submitted email.

## What to inspect

| Evidence | Location | What it establishes |
|---|---|---|
| Evaluation scorecards | docs/evaluation-results.md and docs/adaptation-results.md | Passed, failed and unrun cases, version context and limits |
| Raw Apollo traces and conversations | ai-news-desk/tmp/regressions/, ai-news-desk/tmp/evaluations/ | Actual inputs, interpretations, rules, actions and receipts |
| Changing-evidence demo | evidence/adaptation-*/ | Original article, provider update, raw turn traces, linked threads, assertions and ledger state |
| Local tests | tests/ and evidence/local-tests.txt | Atomic reservations, concurrency, freshness, provenance, HTTP and retries |
| Historical replay | fixtures/historical/ and evidence/historical-results.json | Sourced short news excerpts and pre-event daily closes; no intraday or returns claim |
| Profitability | docs/profitability-results.md, docs/profitability-method.md, evidence/profitability-results.json, fixtures/profitability/ | Conditional historical P&L, actual no-trade result, costs, baseline/sensitivity comparisons, trades, daily equity and hashes |
| Quant experiments | docs/quant-experiment-results.md, docs/experiment-log.md, evidence/experiments/quant-v1/ | RSI/Bollinger/event-rule comparisons, chronological split, rejected candidates, real Apollo captures and platform notes |
| Live worker | evidence/worker/, live-ledger.json and live-metrics.json | Actual live RSS delivery through CLI, persistent outcomes and reported usage |
| Engineering iteration | docs/improvement-log.md | Failed attempts and fixes, including retained same-thread recovery failures |
| Costs and latency | Raw trace usage/took_ms, evaluation spend/timing, metrics.json and runs.jsonl | Reported USD and separate runtime/client/evaluation latency; unavailable values remain unknown |
| Platform feedback and next steps | docs/platform-feedback.md and docs/next-week.md | Reproduction details, known limitations, deferred integrations |

## Reviewer commands

```sh
python3 -m unittest discover -s tests -v
python3 scripts/report_evidence.py
python3 scripts/report_profitability.py --check  # offline, no account needed
python3 scripts/report_experiments.py --check  # offline strategy comparison
python3 scripts/demo_adaptation.py  # needs authenticated Apollo CLI and the desk service
python3 scripts/package_submission.py
```

Use the exact worker message and test caller from README for the supported autonomous contract. The generic-request exploratory failures remain visible; they are not counted as successes. Initial market revision is supplied by the host as zero; only a trusted provider update can advance it. A new provider update is delivered as a new processing attempt linked to the same event and ledger. Do not describe this as successful resumption of a closed action in the same Apollo thread.

The adapter and ledger use synthetic market data for the changing-evidence demonstration. Live quotes are unavailable. No real orders, fills or personal financial records are present. The temporary tunnel and local processes are not durable hosting. On December 3, the owner confirmed sharing Apollo access with Jessica's email; recipient-side access has not been independently tested. GitHub access is separate. No submission email has been sent by this agent.
