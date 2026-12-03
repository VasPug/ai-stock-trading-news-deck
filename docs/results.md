# Results at a glance

These are different tests of the system. A rule-correct decision is not evidence that the trading signal is profitable.

| Question | Observed result | Detail |
|---|---|---|
| Does the scripted Apollo flow choose the expected write? | Final regression: **24/24 passed** across three-turn conversations. | [Native evaluation](evaluation-results.md) |
| Does it handle changing trusted evidence? | Two linked-attempt demos passed all six state assertions: stale quote blocked, fresh revision allowed one $100 reservation, prior receipt stayed in history, and retries or overrides added none. Earlier attempts failed. | [Adaptation results](adaptation-results.md) |
| Does the service protect reservations? | Local tests cover freshness, concurrency, duplicate delivery, commit-time rechecks, and receipt recovery. | [Tests](../tests/) · [test output](../evidence/local-tests.txt) |
| Does live delivery work? | RSS ingestion and receipt-confirmed **CLI** delivery were captured. Live market data remained unavailable. | [Worker evidence](../evidence/README.md) |
| Did the original historical agent trade? | No. All three receipts recorded no trade: **$0 trading P&L** before inference cost. | [Historical checks](../evidence/historical-results.json) |
| Would its signal have made money in the small replay? | One conditional $100 trade earned **$8.07** net over five sessions; matched SPY lost **$2.16**. This assumes hypothetical execution. | [Profitability report](profitability-results.md) |
| Did added indicators improve it? | No. Baseline earned **$21.78** on earlier events and lost **$24.86** on later validation; RSI, Bollinger, and event rules tied or worsened profit. | [Quant comparison](quant-experiment-results.md) |

**Known failures:** Generic-request exploratory evaluations failed; a closed Apollo action did not resume successfully in the same thread. The supported worker contract uses explicit outcome requests and a new attempt tied to the same event. [All native run counts](evaluation-results.md) · [failed adaptation attempts](adaptation-results.md).

**Interpretation:** The price replays are small, retrospective, and conditional on historical assumptions. They do not establish an investment edge. The private draft and CLI path are demonstrated; stable hosting, reviewer access, live quotes, and live Events API delivery are not yet verified. [Method](profitability-method.md) · [Raw evidence](../evidence/README.md).
