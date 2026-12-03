# Architecture

The system turns one news item into one auditable fictional decision. Apollo handles interpretation and declared policy; the Python ledger is the transaction authority.

```mermaid
flowchart LR
  A["BBC technology RSS"] --> B["Worker<br/>immutable article + outbox"]
  B --> C["Apollo<br/>ticker, sentiment, exact passage"]
  D["Desk service<br/>article + market + account facts"] --> C
  C --> E["Declared rules<br/>order, no trade, block, or review"]
  E --> F["Desk service<br/>recheck at commit"]
  F --> G["SQLite<br/>receipt + optional $100 reservation"]
  G --> B
```

## Boundaries that matter

- **Article text is evidence.** It cannot change policy or request tools. Apollo derives the ticker, sentiment, event type, and a verbatim supporting passage. The service checks that the passage occurs in the article; semantic accuracy is still a model risk.
- **Trusted facts decide eligibility.** The service supplies article provenance, market timestamps, completed closes, and fictional account state. Unknown, stale, future, or missing data cannot authorize an order.
- **Commit is atomic.** SQLite `BEGIN IMMEDIATE`, integer cents, and unique event/ticker keys protect cash and exposure under concurrent retries. The service rechecks every order rule before reserving $100. A receipt records the evidence and rule snapshot; no fill is invented.
- **A delivery acknowledgment is not completion.** The worker keeps a durable outbox and waits for a persisted receipt. Failed or lost responses are retried up to three times.

A trusted market update creates a new revision. A new Apollo processing attempt for the same event can replace a dependency block while keeping the earlier receipt in history; repeats cannot create a second reservation. [Changing-evidence evidence](adaptation-results.md).

## Scope and limits

The configured live source is BBC technology RSS. Live quotes and price history are unavailable, so live items cannot pass the purchase gates. Synthetic cases test rules; historical prices support separate hypothetical research. The CLI is the demonstrated transport. The Events API has local tests but no live delivery verification. Generic requests can ask for clarification, and resuming a closed action in the same Apollo thread failed. [Results](results.md) · [Runbook](runbook.md).
