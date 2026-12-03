"""Run the existing Apollo CLI and save redacted raw evidence plus wall latency.

Usage: python3 scripts/capture_apollo.py LABEL chat ...
No custom agent CLI: arguments after LABEL pass unchanged to Apollo.
"""

import hashlib
import json
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from desk.evidence import extract_traces, redact

root = Path(__file__).resolve().parents[1]
label = sys.argv[1]
if not label.replace("-", "").replace("_", "").isalnum():
    raise SystemExit("Use a simple label")
command = ["apollo", "--json", *sys.argv[2:]]
started = datetime.now(timezone.utc).isoformat()
before = time.monotonic()
proc = subprocess.run(
    command, cwd=root / "ai-news-desk", capture_output=True, text=True
)
elapsed = time.monotonic() - before
try:
    payload = json.loads(proc.stdout)
except ValueError:
    payload = {"unparsed_stdout": proc.stdout}
directory = (
    root
    / "evidence"
    / f"{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}-{label}"
)
directory.mkdir(parents=True, exist_ok=False)
(directory / "response.json").write_text(json.dumps(redact(payload), indent=2) + "\n")
(directory / "stderr.txt").write_text(redact(proc.stderr))
files = sorted((root / "ai-news-desk/bundle/src").rglob("*.yaml"))
digest = hashlib.sha256()
for path in files:
    if path.name == "secrets.yaml":
        continue
    digest.update(str(path.relative_to(root)).encode())
    digest.update(path.read_bytes())
traces = extract_traces(payload)
record = dict(
    label=label,
    started_at=started,
    command=command,
    exit_code=proc.returncode,
    client_wall_s=elapsed,
    authored_tree_sha256=digest.hexdigest(),
    traces=traces,
    evidence=str(directory.relative_to(root)),
)
(directory / "metrics.json").write_text(json.dumps(record, indent=2) + "\n")
with (root / "evidence/runs.jsonl").open("a") as f:
    f.write(json.dumps(record) + "\n")
print(
    json.dumps(
        {k: v for k, v in record.items() if k not in ["traces", "command"]}, indent=2
    )
)
print(
    json.dumps(
        [
            {
                "runtime_ms": t["runtime_ms"],
                "reported_usd": t["reported_usd"],
                "wrote": t["wrote"],
            }
            for t in traces
        ]
    )
)
raise SystemExit(proc.returncode)
