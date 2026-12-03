# Profitability results

Hypothetical historical price returns, generated offline from frozen inputs. These are separate from the 24/24 rule-correctness score. [Method and limitations](profitability-method.md) · [Full trades, equity curves and hashes](../evidence/profitability-results.json).

## Primary result: five sessions

Start with $10,000 cash. Each selected trade buys $100 at the next session open and exits at the fifth session close. Apply 10bps adverse slippage and $0.01 commission per side. Returns exclude dividends. All three historical agent receipts abstained; the conditional replay uses their original interpretations plus the pre-event trend filter under assumed historical execution.

| Scenario | Trades | Gross P&L | Trading costs | Net P&L | Return on deployed | Return on $10,000 | Win rate | Max daily drawdown |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Observed receipt orders | 0 | $0.0000 | $0.0000 | $0.0000 | n/a | 0.0000% | n/a | 0.0000% |
| Conditional agent signal | 1 | $8.3036 | $0.2364 | $8.0672 | 8.0672% | 0.0807% | 100.0000% | 0.0435% |
| Buy every event | 3 | $9.0940 | $0.6776 | $8.4164 | 2.8055% | 0.0842% | 66.6667% | 0.0699% |
| SPY every event | 3 | $0.9406 | $0.6613 | $0.2794 | 0.0931% | 0.0028% | 33.3333% | 0.0223% |
| SPY on selected dates | 1 | $-1.9420 | $0.2159 | $-2.1579 | -2.1579% | -0.0216% | 0.0000% | 0.0216% |

Conditional signal minus timing-matched SPY: **$+10.2251**. Cash earns $0 with no interest assumption. Profit factor is in the JSON; null means undefined because there are no losing trades, not proof of an infinite edge.

## Every event, including abstentions

Forward P&L below is what a hypothetical $100 purchase of each ticker would have returned. Skipped rows are opportunity diagnostics, not agent trades.

| Event | Original interpretation | Signal selected | Reason | Entry | Exit | Hypothetical net P&L |
|---|---|---|---|---|---|---:|
| NVDA 2024-05-22 | favorable | True | favorable and uptrend | 2024-05-23 | 2024-05-30 | $+8.0672 |
| MSFT 2024-04-25 | favorable | False | SMA5 does not exceed SMA20 | 2024-04-26 | 2024-05-02 | $-3.6896 |
| AMD 2024-04-30 | unfavorable | False | interpretation is not favorable | 2024-05-01 | 2024-05-07 | $+4.0388 |

## Holding-period sensitivity

The five-session result is primary; the other horizons are not independently selected strategies.

| Sessions | Conditional net P&L | Matched SPY net P&L | Buy every event net P&L |
|---|---:|---:|---:|
| 1 | $+1.5125 | $-1.5306 | $-2.9310 |
| 5 | $+8.0672 | $-2.1579 | $+8.4164 |
| 20 | $+23.7863 | $+1.9430 | $+38.4128 |

## Costs

- zero_cost: conditional five-session net P&L $+8.3036.
- base: conditional five-session net P&L $+8.0672.
- stress: conditional five-session net P&L $+7.7434.

Original Apollo inference cost for all three decisions: 0.007437064 USD (coverage complete: True). No new model calls were made for this report.
- Observed receipt orders after reported inference: -0.007437064 USD.
- Conditional agent signal after reported inference: 8.05977518279811 USD.

Infrastructure/data costs are unknown; these are not all-in business profits.

## Limits and reproduction

Three selected excerpts and only one qualifying signal cannot establish an investment edge. No holdout, annualized Sharpe or statistical significance is claimed. The actual historical receipts remain no-trade; conditional returns are not realized profits.

Run `python3 scripts/report_profitability.py` to regenerate or add `--check` to verify the checked-in JSON and this report. This is offline and runs in `make check`. The explicit `python3 scripts/fetch_profitability_prices.py` command refreshes public outcome archives and changes their hashes; it is never invoked by CI.
