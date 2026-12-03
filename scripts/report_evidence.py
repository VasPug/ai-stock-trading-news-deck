"""Build a concise, reproducible report from retained platform and ledger evidence."""

import json
import math
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from desk.evidence import extract_traces

ROOT = Path(__file__).resolve().parents[1]


def distribution(values):
    values = sorted(v for v in values if v is not None)
    if not values:
        return "not reported"
    return f"n={len(values)}, median={statistics.median(values):.3f}, p95={values[math.ceil(0.95 * len(values)) - 1]:.3f}"


lines = [
    "# Evaluation results",
    "",
    "Generated from retained evidence; no manual pass-rate overrides. Costs are platform-reported USD, not a billing reconciliation.",
    "",
    "## Native Apollo conversations",
    "",
    "| Run | Cases passed | Failed | Unrun | Reported run cost |",
    "|---|---:|---:|---:|---:|",
]
for filename in [
    "exploratory-02-status.json",
    "regression-03-status.json",
    "adaptation-evaluation-intermediate-status.json",
    "adaptation-evaluation-final-status.json",
    "adaptation-regression-final-status.json",
]:
    if not (ROOT / "evidence" / filename).exists():
        continue
    p = json.loads((ROOT / "evidence" / filename).read_text())["data"]
    r = p["result"]
    cost = sum(s["priced_usd"] for s in p.get("spend", []))
    lines.append(
        f"| {p['evaluation_id']} | {r['passed']}/{r['total']} | {r['failed']} | {r['not_run']} | ${cost:.6f} |"
    )
    if p.get("kind") == "regression":
        native = p
lines += [
    "",
    "Exploratory failures remain failures. Generic requests sometimes trigger clarification. The accepted retry grader conflicts with its explanation; the generated timeout case incorrectly expected acceptance for a dependency-timeout fixture. Neither is relabeled as a pass. The scripted suite uses the actual worker delivery contract and code-graded writes/stored outcomes.",
    "",
    "Native regression agent execution time across each three-turn conversation (seconds): "
    + distribution([t["timing"]["agent_ms"] / 1000 for t in native["trials"]]),
    "Native regression wall time across each conversation including grading and capacity wait (seconds): "
    + distribution([t["timing"]["wall_ms"] / 1000 for t in native["trials"]]),
    "",
    "## Marked conversations",
    "",
    "| Case | Verdict | Transcript and trace |",
    "|---|---|---|",
]
for t in native["trials"]:
    case = t["scenario_code"]
    rel = f"../ai-news-desk/tmp/regressions/{native['evaluation_id']}/{case}%231"
    lines.append(
        f"| {case} | {t['status'].upper()} | [Transcript]({rel}/transcript.md), [trace]({rel}/trace.json) |"
    )
lines += [
    "",
    "## Direct runtime traces",
    "",
    "| Capture | Runtime ms | Client wall seconds | Reported USD | Writes |",
    "|---|---:|---:|---:|---|",
]
for directory in sorted((ROOT / "evidence").glob("*")):
    if not directory.is_dir() or not (directory / "metrics.json").exists():
        continue
    metric = json.loads((directory / "metrics.json").read_text())
    payload = json.loads((directory / "response.json").read_text())
    for trace in extract_traces(payload):
        lines.append(
            f"| {metric['label']} | {trace['runtime_ms']} | {metric['client_wall_s']:.3f} | {trace['reported_usd']} | {trace['wrote']} |"
        )
lines += [
    "",
    "Runtime metrics above are re-extracted from the raw responses using the corrected cost parser. Earlier capture files with null metrics are retained, not overwritten. No statistical inference is made from the small historical sample.",
    "",
    "## Historical checks",
    "",
    "Three sourced earnings excerpts paired with daily prices passed company, expected business direction, pre-event window and no-order assertions. See [receipts and assertions](../evidence/historical-results.json). This is a narrow excerpt/feature replay: exact publication times and intraday quotes are unavailable, issuer archives are outside the configured live feed, and current historical prices may contain retrospective split adjustments. Those original checks did not score returns. The separate [profitability report](profitability-results.md) now measures hypothetical forward P&L with costs and baselines, preserving the actual no-trade receipts. No point-in-time trading or full-article accuracy claim is made.",
    "",
    "## Live delivery",
    "",
    "[Live CLI worker](../evidence/live-cli-worker.json): 21 RSS items ingested, three delivered, three persistent decisions, zero delivery failures. Market data remained unavailable. The Events API transport has local tests but no live execution evidence.",
    "",
    "## Release decision",
    "",
    "Private draft demo: ready for review with the explicit worker contract. General conversational autonomy and Events API deployment: not approved by this evidence. Native sandbox writes prove routing; the separate SQLite concurrency and HTTP tests prove reservation invariants.",
]
(ROOT / "docs/evaluation-results.md").write_text("\n".join(lines) + "\n")
print("Wrote docs/evaluation-results.md")
