# Strategy experiment history

## quant-v1 — December 2, 2026

**Decision: retain the existing baseline.** RSI, Bollinger and event-specific confirmation were implemented and evaluated as research candidates, but none justified promotion. The active Apollo trading policy remains v0.3: favorable supported news plus SMA5 > SMA20, with all existing safety gates. Candidate rules are executable in `desk/strategy.py`; they are not silently added to the active order gate.

[Detailed comparison](quant-experiment-results.md) · [Frozen protocol](quant-experiment-plan.md) · [Machine-readable record](../evidence/experiments/quant-v1/results.json) · [Captured Apollo interpretations](../evidence/experiments/quant-v1/interpretations.json).

| Variant / hypothesis | Earlier-period net P&L | Later validation net P&L | Result |
|---|---:|---:|---|
| Baseline, favorable + SMA5 > SMA20 | +$21.7779 | −$24.8645 | Highest selection profit, with simpler rules winning ties; retained, not endorsed as profitable |
| RSI14 50–70 avoids weak/overextended momentum | +$21.2894 | −$24.8645 | Earlier profit regressed $0.4885; drawdown improved there, but no later improvement |
| Bollinger20 z-score 0–2 avoids extended entries | +$21.7779 | −$25.8029 | Earlier tie; later profit regressed $0.9383 |
| Event-specific RSI/Bollinger confirmation | +$21.7779 | −$25.8029 | Earlier tie; later profit regressed $0.9383; no promotion |

All dollar figures are hypothetical five-session price returns after 10bps slippage and $0.01 commission each side. Start with $10,000 and use $100 notional per trade. The original 16 Apollo decisions abstained because historical source/time/quote gates were not satisfied. Total inference cost was $0.037374484, shared across variants. Infrastructure costs and dividends are excluded. The original three-case +$8.07 diagnostic remains archived; this broader sample shows why it was insufficient evidence of an edge.

### Reproducible sequence

1. Committed the candidate definitions, thresholds, dataset rule and promotion criteria before computing forward returns: Git commit `a34292188cdfc7402a28b632f74344d6b082758f`.
2. Collected all 12 calendar-2024 earnings announcements for NVDA/MSFT/AMD using a uniform total-revenue and year-over-year summary, plus four named product/regulatory/acquisition examples. All are labeled sourced paraphrases, not full articles. Archived Yahoo bars include 100 prior sessions for indicators. Original fixtures remain unchanged.
3. Captured each summary once through the actual Apollo CLI/private draft. Retained input, output, receipt, exact supporting passage, program fingerprint, per-call USD and monotonic latency. All 16 calls completed; no forward prices or expected interpretations were supplied to Apollo. The capture's original `started_at` field was populated on completion; use `client_wall_s` for durations, not that field as a precise request-start timestamp.
4. Calculated every variant on identical interpretations and price archives. Nine events before July 1 selected a strategy; seven later events were validation. Selection chose baseline before inspecting validation for promotion; no alternate candidate was selected from validation. Price, news, code and capture hashes are retained.
5. Tested indicator formulas, thresholds, event actions, safety vetoes, future-data exclusion, warmup/session completeness, selection tie-breaking and rejection of validation-driven reselection. Run `make check` to check both previous profitability and new experiment reports offline.
6. Used a named Apollo regression for five unchanged baseline event-routing scenarios: five passed, zero failed/disputed/unrun, at $0.03747949 reported run cost. Its results and annotation are stored next to the experiment; external P&L is explicitly not a native Apollo judge score. Combined interpretation plus native regression cost: $0.074853974, excluding infrastructure. The full local suite passes 68 tests.
7. Independent review verified the arithmetic/selection and found a timeout-capture gap. Fixed persistence of partial failed calls and blocking of silent retries, including after a receipt commits; also corrected future capture start/completion timestamps. Existing 16 captures remain intact. Follow-up review found no remaining issue.

### Platform tracking

[Open the private Apollo agent](https://apollo.aui.io/?org=6b0f45706184ce2cb7d232f9&account=6b0f45706184ce2cb7d232fb&agent=6b10af3ac3660743a44c30a5&version=6b10af3ac3660743a44c30a6%40v0.3). Native run `reg-d285b37d50af` carries an experiment note and a result annotation. The build bundle includes a short research summary under `brief/quant-experiments.md`. No live branch is changed. Apollo supports run notes/annotations and same-plan evaluation replay; the inspected CLI does not expose a custom financial-metric leaderboard, so Git JSON/Markdown is the numerical system of record.

Validation was valid/pushable with four existing warnings on unchanged program declarations: one critical-obligation wording mismatch and three confirmation-contract notices. This change alters build records only. It does not claim a warning-free native program or repair generic conversational limitations; real-order rejection remains enforced by simulation-only capabilities and ledger guards.

### What this does not prove

This is retrospective chronological validation with selected summaries, not an unseen model holdout or a representative full-news corpus. The pretrained model may know the events; summary construction limits interpretation difficulty. The adverse regulatory example is only one event, acquisitions only one, and no macro event is in the return corpus. Those branches are covered by deterministic tests, not a meaningful per-category profit estimate. Later-period losses mean this work supplies no evidence for deploying real-money trading.

Future experiments must get a new ID and frozen protocol. Do not retune quant-v1 thresholds using its validation losses. Next useful step: a predeclared larger corpus and forward paper trading, with executable timestamps, dividends and a realistic fill model.
