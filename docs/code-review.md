# Code review

An independent read-only Codex reviewer inspected the Python service, ledger, worker, scripts and tests before the first GitHub push. The review found two correctness issues; neither required an architectural rewrite.

| Finding | Fix | Regression evidence |
|---|---|---|
| A delayed decision/review write from revision 0 could replace a dependency block after revision 1 arrived, preventing a valid purchase. | Share the existing revision check across order, decision and review writes. Preserve the original receipt when rejecting a stale write. | `test_stale_decision_retry_cannot_block_a_new_revision`, `test_stale_review_cannot_replace_a_dependency_block`; before/after outputs under `evidence/code-review-revision-*` |
| A transport error after a committed decision moved an outbox item to failed/exhausted, which reconciliation ignored. | Reconcile receipts across every unfinished status and clear obsolete transport errors when the receipt establishes completion. Only queued/sending items undergo acknowledgement timeout handling. | `test_commit_receipt_wins_over_failed_or_exhausted_transport`, `test_lost_events_response_after_commit_is_reconciled_in_same_poll`; before/after outputs under `evidence/code-review-reconciliation-*` |

The reviewer also identified missing direct coverage for the Events API adapter. Added offline tests for request identity/context, queue acknowledgement, malformed acknowledgements and response loss after commit. These are transport contract tests, not live Events API verification.

Cleanup keeps the implementation small: one shared revision check, no new framework or runtime dependency, a shorter README, a separate runbook, an evidence index, and one CI workflow for tests/lint/format on Python 3.9 and 3.12. Downloaded Apollo scaffolding, mutable databases, tokens and generated ZIPs are excluded from Git.

The existing native Apollo evaluation results remain historical records for the unchanged declaration tree. Local tests cover these backend fixes; CI verifies the committed repository. Generic-request clarification, same-thread closed-action resumption, temporary hosting and unverified live Events API delivery remain documented limitations, not silently waived review findings.

Follow-up independent review confirmed both findings resolved with no remaining actionable issues in the targeted scope. All 15 focused adaptation/worker tests passed during re-review. The full local suite and GitHub CI are recorded separately. Removed the unused PyYAML development dependency; Ruff is the only development package.

The first CI attempt did not run tests: `ubuntu-latest` resolved to Ubuntu 26.04, whose setup-python manifest lacks Python 3.9. Pinned Ubuntu 22.04, verified against the official Python distribution manifest, so the declared minimum Python version remains tested instead of silently dropping it.
