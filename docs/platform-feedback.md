# Platform feedback and known limitations

These notes are prepared for the take-home; no feedback message has been sent externally.

| Finding | Evidence | Interpretation / improvement |
|---|---|---|
| Native regression refuses an external test ledger | `evidence/20261203T000656Z-native-regression-01/response.json`, `outside_the_sandbox` | Document the sandbox-only requirement prominently; keep transaction testing separate. |
| Regression requires exploratory evaluation of the same program first | `evidence/20261203T000930Z-native-regression-02/response.json`, `simulated_customers_first` | Useful gate; include an explicit ordered quickstart. |
| Accepted retry grading contradicts its own explanation | `eval-4d43f131d82a`, accepted retry transcript/trace/verdict | Reported failed despite an acknowledged order and no-op redelivery. Sandbox does not implement a cash-reservation transaction; the generated question overclaims the available evidence. Retain failure and prove reservation invariants locally. |
| Generated timeout case expected an accepted order | Same exploratory run, timeout case | The fixture represents market dependency timeout, not lost response after commit. Separate these scenarios explicitly; generated plans need review. |
| Generic event wording asks for clarification | Cash, review and stale-quote exploratory traces | Our capability contract requires explicit write requests. Worker messages now explicitly request all three policy-gated outcomes; 24 scripted cases pass. Generic conversational autonomy remains a known limitation. |
| Some evaluation flags were refused | `evidence/20261203T001025Z-exploratory-01/response.json`, `bad_evaluation_config` | Minimal invocation succeeds. Exact rejected field not isolated; do not claim a confirmed platform defect. |
| Cost appears in multiple shapes | Empty baseline raw trace: `usage.metered.cost_usd` vs message-level cost | Capture full usage receipts, distinguish metered from billed amounts and unknown from zero. Parser corrected with tests. |
| No documented mockdb transaction guarantee | Advisor evidence and published runtime interface | SQLite fallback owns atomic reservations; mockdb is a behavioral stand-in. |

Validation has no errors/high findings. The critical obligation wording has a nonmatching-line warning; the order refusal policy and 24 real-order-override checks remain the demonstrated enforcement. Three confirmation-contract notices explain explicit-request semantics; they are not suppressed.

## Changing-evidence follow-up

Trusted context refresh correctly re-read market data and recomputed eligibility in the same thread, but the earlier refused action remained closed; the trace planned `already:a1.1` despite current eligibility. Adding the revision to the action identity and explicitly asking for a new attempt did not make same-thread execution succeed. The supported demo starts a new worker processing attempt for the same event. Failed traces remain under evidence/adaptation-*. No same-thread success is claimed. Multi-capability messages can also produce confusing sibling-refusal wording alongside an accepted receipt; action/state assertions are separated from presentation quality.
