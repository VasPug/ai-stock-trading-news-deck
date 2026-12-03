# Current status

- Authenticated through `apollo login`; CLI 0.1.122, Beta 0.11.24.
- Private AI News Desk saved as v0.3; serving revision has not been promoted.
- 24 native regression scenarios passed; five exploratory scenarios failed (details retained).
- Three historical excerpt replays passed their narrow checks with real daily prices and missing intraday quotes explicitly preserved.
- Real RSS poll: 21 articles ingested, three CLI deliveries, three ledger decisions, zero transport failures.
- SQLite transaction invariants, HTTP boundary, worker retry/reconciliation and metric parsing have automated local coverage.
- Remaining deployment work: stable host, Events API agent key/live verification, reviewer access. General conversational autonomy remains a measured limitation.
- Nothing has been emailed or submitted. No real brokerage integration or personal portfolio data.

Current local operation: the CLI worker is polling every 15 minutes, delivering at most three pending articles per cycle. Two observed cycles have produced six receipt-confirmed decisions. The authenticated service and temporary tunnel must remain running.

Latest revision: v0.3; 36 local tests and 24 final native regression cases passed. Two linked-attempt adaptation demonstrations passed. Same-thread closed-action resumption and generic wording remain failed/limited. Final package includes all outcomes, not only successes.
