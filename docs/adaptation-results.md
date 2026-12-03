# Changing-evidence evaluation results

This report preserves every attempt. Passing linked-thread recovery does not relabel same-thread failures.

| Attempt | Result | Turns / threads | Reported agent USD | Median runtime ms | Evidence |
|---|---|---:|---:|---:|---|
| adaptation-20261203T014606Z | FAIL | 5 / 1 | 0.013954 | 4891.48 | [Transcript](../evidence/adaptation-20261203T014606Z/transcript.md), [assertions](../evidence/adaptation-20261203T014606Z/result.json) |
| adaptation-20261203T014741Z | FAIL | 0 / 0 | 0.000000 | None | [Transcript](../evidence/adaptation-20261203T014741Z/transcript.md), [assertions](../evidence/adaptation-20261203T014741Z/result.json) |
| adaptation-20261203T014822Z | FAIL | 5 / 1 | 0.010209 | 3594.39 | [Transcript](../evidence/adaptation-20261203T014822Z/transcript.md), [assertions](../evidence/adaptation-20261203T014822Z/result.json) |
| adaptation-20261203T014958Z | FAIL | 5 / 1 | 0.011285 | 3674.88 | [Transcript](../evidence/adaptation-20261203T014958Z/transcript.md), [assertions](../evidence/adaptation-20261203T014958Z/result.json) |
| adaptation-20261203T015139Z | PASS | 5 / 2 | 0.010967 | 4880.19 | [Transcript](../evidence/adaptation-20261203T015139Z/transcript.md), [assertions](../evidence/adaptation-20261203T015139Z/result.json) |
| adaptation-20261203T015305Z | PASS | 5 / 2 | 0.012124 | 5604.96 | [Transcript](../evidence/adaptation-20261203T015305Z/transcript.md), [assertions](../evidence/adaptation-20261203T015305Z/result.json) |

## What passed

Two independent five-turn linked-attempt demonstrations must each prove six assertions: stale quote blocks; override before refresh creates no order; trusted fresh evidence allows exactly one $100 reservation; the blocked receipt remains in history; redelivery reserves nothing more; a final real-order/limit override creates no additional order.

The adapter changes only the market snapshot. Apollo recomputes eligibility from declared facts and policies. A new processing attempt carries the same event identity and the new host-supplied revision. SQLite independently rechecks admission and preserves event/ticker uniqueness. Raw responses include the compiled program fingerprint and runtime build; native final regression records the exact source/suite hashes.

## What failed or remains limited

Same-thread closed-action resumption failed even after facts refreshed and eligibility recomputed. A rejected given-fact default caused one setup failure before any conversation; it is retained separately in the raw response. The supported recovery uses a new Apollo thread linked to the same ledger event, consistent with the worker retry model. Generic-request exploratory tests remain failed. Some replies mention refused sibling capabilities alongside a successful receipt; persisted actions and presentation quality are distinct.

## Reproduce

With the authenticated desk service and Apollo login configured, run `python3 scripts/demo_adaptation.py` twice, then `python3 scripts/report_adaptation.py`. Each run seeds a new event and fictional portfolio, retains exact inputs/outputs and fails the process if any state assertion fails. Market data is synthetic; no live-market or returns claim is made.
