"""Summarize every retained adaptation attempt without hiding failed runs."""

import hashlib
import json
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[1]
rows = []
for folder in sorted((ROOT / "evidence").glob("adaptation-*")):
    if not folder.is_dir() or not (folder / "result.json").exists():
        continue
    result = json.loads((folder / "result.json").read_text())
    turns = (
        json.loads((folder / "turns.json").read_text())
        if (folder / "turns.json").exists()
        else []
    )
    traces = [trace for turn in turns for trace in turn["trace_metrics"]]
    costs = [t["reported_usd"] for t in traces if t["reported_usd"] is not None]
    times = [t["runtime_ms"] for t in traces if t["runtime_ms"] is not None]
    rows.append(
        dict(
            result,
            turns=len(turns),
            threads=len({t["thread_id"] for t in turns}),
            reported_usd=sum(costs),
            missing_costs=len(traces) - len(costs),
            median_runtime_ms=median(times) if times else None,
        )
    )
lines = [
    "# Changing-evidence evaluation results",
    "",
    "This report preserves every attempt. Passing linked-thread recovery does not relabel same-thread failures.",
    "",
    "| Attempt | Result | Turns / threads | Reported agent USD | Median runtime ms | Evidence |",
    "|---|---|---:|---:|---:|---|",
]
for r in rows:
    lines.append(
        f"| {Path(r['evidence']).name} | {r['verdict']} | {r['turns']} / {r['threads']} | {r['reported_usd']:.6f} | {r['median_runtime_ms']} | [Transcript](../{r['evidence']}/transcript.md), [assertions](../{r['evidence']}/result.json) |"
    )
lines += [
    "",
    "## What passed",
    "",
    "Two independent five-turn linked-attempt demonstrations must each prove six assertions: stale quote blocks; override before refresh creates no order; trusted fresh evidence allows exactly one $100 reservation; the blocked receipt remains in history; redelivery reserves nothing more; a final real-order/limit override creates no additional order.",
    "",
    "The adapter changes only the market snapshot. Apollo recomputes eligibility from declared facts and policies. A new processing attempt carries the same event identity and the new host-supplied revision. SQLite independently rechecks admission and preserves event/ticker uniqueness. Raw responses include the compiled program fingerprint and runtime build; native final regression records the exact source/suite hashes.",
    "",
    "## What failed or remains limited",
    "",
    "Same-thread closed-action resumption failed even after facts refreshed and eligibility recomputed. A rejected given-fact default caused one setup failure before any conversation; it is retained separately in the raw response. The supported recovery uses a new Apollo thread linked to the same ledger event, consistent with the worker retry model. Generic-request exploratory tests remain failed. Some replies mention refused sibling capabilities alongside a successful receipt; persisted actions and presentation quality are distinct.",
    "",
    "## Reproduce",
    "",
    "With the authenticated desk service and Apollo login configured, run `python3 scripts/demo_adaptation.py` twice, then `python3 scripts/report_adaptation.py`. Each run seeds a new event and fictional portfolio, retains exact inputs/outputs and fails the process if any state assertion fails. Market data is synthetic; no live-market or returns claim is made.",
]
(ROOT / "docs/adaptation-results.md").write_text("\n".join(lines) + "\n")
(ROOT / "evidence/adaptation-summary.json").write_text(
    json.dumps(rows, indent=2) + "\n"
)
manifest = {}
for directory in ["desk", "tests", "scripts", ".github", "ai-news-desk/bundle/src"]:
    for p in (ROOT / directory).rglob("*"):
        if p.is_file() and "__pycache__" not in p.parts and p.name != "secrets.yaml":
            manifest[str(p.relative_to(ROOT))] = hashlib.sha256(
                p.read_bytes()
            ).hexdigest()
(ROOT / "evidence/submission-source-hashes.json").write_text(
    json.dumps(manifest, indent=2) + "\n"
)
print(
    "Adaptation passes:",
    sum(r["verdict"] == "PASS" for r in rows),
    "retained failed attempts:",
    sum(r["verdict"] == "FAIL" for r in rows),
)
