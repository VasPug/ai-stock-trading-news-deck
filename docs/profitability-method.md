# Profitability evaluation

Added December 2, 2026 at the owner's request. Profit is now a required evaluation dimension, separately from rule correctness. The implementation and its assumptions are fixed before inspecting forward returns.

## Two distinct questions

- **Observed agent:** What happened to the orders in the retained historical receipts? All three receipts say no trade. Trading P&L is zero; inference still costs money.
- **Conditional signal replay:** Would the saved Apollo favorable interpretation plus the existing SMA5 > SMA20 filter have made money if historical execution had been available? Use all three existing cases, including rejected cases. This explicitly relaxes source/time/quote availability for research only; it does not change the live agent or relabel its no-trade receipts.

A strict-receipt-only report cannot test a strategy with no trades. Replacing receipts with fabricated accepted orders would be misleading. The selected approach reports both, plus baselines. These are implementation choices, not user-specified trading preferences.

## Fixed assumptions

- Existing NVDA, MSFT and AMD excerpts and original Apollo interpretations; no new model calls, labels or post-return signal tuning. Recompute the trend using the original 20 closes strictly before publication. Future bars are used only to score outcomes.
- $10,000 fictional initial cash; $100 long-only fractional-share notional per selected event, no leverage or reinvestment of profits into larger trades. Reject a simulation if cash or 10% per-ticker entry exposure would be exceeded.
- Enter at the first market session open strictly after the publication date. Exact publication times are unknown. Primary exit: close of the fifth session counting entry as session one. One- and twenty-session exits are sensitivity analyses, not alternate winners to choose from.
- 10 basis points adverse slippage at each entry/exit, plus $0.01 commission each side. Show zero-cost and 25-basis-point scenarios as cost sensitivity. These are assumptions, not measured broker costs.
- Yahoo daily OHLC on its split-adjusted price basis; fractional units are normalized historical units, not original pre-split share counts. Price returns exclude cash dividends, taxes, borrow costs and interest on idle cash. No double split adjustment. Retain complete raw responses, URLs, retrieval times and SHA-256 hashes.
- Baselines: cash; buy every excerpt's ticker regardless of interpretation/trend; SPY on every event date; SPY only on the selected signal's dates. Each uses identical notional, holding period and costs. Timing-matched SPY is the signal comparison, not full-period buy-and-hold.
- Report dollar gross/net P&L, trading costs, return on deployed notional, return on initial capital, win rate, profit factor (undefined without losses), daily-close portfolio maximum drawdown, equity curve, per-event hypothetical returns and reasons for abstention. Deduct the known cost of all three original inference calls separately; infrastructure/data costs are unknown.
- Missing, duplicate, non-finite or nonpositive required prices, incomplete horizons, mismatched receipts, insufficient history and duplicate event IDs fail the run. SPY's archived dates provide the shared US session calendar for all entry/exit windows; a ticker missing any required session fails instead of shifting dates. This calendar is itself archived market data, not an independent exchange-calendar certification. Never convert missing prices into a flat return or silently drop an event.

## Interpretation

Three hand-selected excerpts are a diagnostic sample, not a representative or held-out investment study. Current models may know historical outcomes; today's price archive is not a certified point-in-time feed. Next-day execution changes the original intraday workflow. No confidence, annualized Sharpe or predictive edge claim is supported. A positive dollar result is a measured hypothetical outcome, not an evaluation pass or proof of profitability.

Next evidence needed: a larger predeclared chronological news corpus, a frozen agent, a genuinely unseen forward paper-trading period, executable timestamped quotes, dividends and a realistic fill model. Keep negative results in the improvement log.

References: [Yahoo's adjusted-price explanation](https://help.yahoo.com/kb/SLN28256.html) and [SEC investor bulletin on hypothetical performance](https://www.investor.gov/introduction-investing/general-resources/news-alerts/alerts-bulletins/investor-bulletins-47).
