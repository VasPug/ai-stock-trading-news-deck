"""Provision native Apollo regression stand-ins. Does not claim transactional coverage."""

import json
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from desk.fixtures import fixture_events
from desk.ledger import Desk

ROOT = Path(__file__).resolve().parents[1]
CHECKOUT = ROOT / "ai-news-desk"


def apollo(*args, stdin=None):
    p = subprocess.run(
        ["apollo", "--json", *args],
        cwd=CHECKOUT,
        input=stdin,
        capture_output=True,
        text=True,
    )
    response = json.loads(p.stdout)
    if not response.get("success"):
        raise RuntimeError(json.dumps(response))
    return response["data"]


binding = json.loads((CHECKOUT / ".apollorc").read_text())
agent_id = binding["agent_id"]
cache = json.loads((Path.home() / ".apollo/mockdb" / f"{agent_id}.json").read_text())
apollo("vault", "set", "MOCKDB_TOKEN", stdin=cache["runtimeKey"])
status = apollo("mockdb", "describe")
(ROOT / "evidence/sandbox-description-initial.json").write_text(
    json.dumps(status, indent=2) + "\n"
)
print("Sandbox description keys:", list(status))
now = datetime(2026, 12, 2, 20, tzinfo=timezone.utc)
events = fixture_events(now)
with tempfile.TemporaryDirectory() as tmp:
    desk = Desk(Path(tmp) / "seed.sqlite", clock=lambda: now)
    desk.seed(events)
    articles = [desk.article(e["id"]) for e in events]
    snapshots = []
    for e in events:
        for ticker in sorted({e["quote"]["ticker"], "UNRESOLVED", "OUTSIDE"}):
            try:
                r = dict(
                    desk.snapshot(e["id"], ticker),
                    dependency_ok=True,
                    dependency_error="none",
                )
            except TimeoutError:
                r = dict(
                    event_id=e["id"],
                    ticker=ticker,
                    dependency_ok=False,
                    dependency_error="market timeout",
                )
            r.pop("rules", None)
            r["id"] = e["id"] + "-" + ticker
            snapshots.append(r)


def collection(name, rows, columns=None):
    if columns is None:
        columns = []
        for key in sorted(set().union(*(r.keys() for r in rows))):
            values = [r.get(key) for r in rows if r.get(key) is not None]
            sample = values[0] if values else ""
            type = (
                "boolean"
                if isinstance(sample, bool)
                else "number"
                if isinstance(sample, (float, int))
                else "text"
            )
            columns.append(
                dict(
                    name=key, type=type, **({"primaryKey": True} if key == "id" else {})
                )
            )
    existing = apollo("mockdb", "collections", "list")
    # A setup rerun uses upsert below; only create absent collections.
    if not any(
        c.get("name") == name
        for c in (
            existing.get("collections", []) if isinstance(existing, dict) else existing
        )
    ):
        apollo(
            "mockdb",
            "collections",
            "create",
            "--name",
            name,
            "--schema",
            json.dumps({"columns": columns}),
        )
    if rows:
        file = ROOT / "fixtures" / f"sandbox-{name}.json"
        file.write_text(json.dumps(rows, indent=2) + "\n")
        apollo(
            "mockdb",
            "seed",
            "--collection",
            name,
            "--file",
            str(file),
            "--mode",
            "upsert",
        )


collection("articles", articles)
collection("snapshots", snapshots)
write_fields = [
    "event_id",
    "ticker",
    "sentiment",
    "evidence",
    "event_type",
    "program_version",
    "outcome",
    "reason",
    "amount_cents",
    "simulated",
]
cols = [
    dict(name="receipt_id", type="text"),
    dict(name="id", type="text", primaryKey=True),
] + [
    dict(
        name=k,
        type="number"
        if k == "amount_cents"
        else "boolean"
        if k == "simulated"
        else "text",
    )
    for k in write_fields
]
for name in ["orders", "reviews", "decisions"]:
    collection(name, [], cols)


def endpoint(slug, spec, params):
    if slug == "snapshot":
        params["revision"] = {"type": "number", "required": False}
    elif slug in {"order", "review", "decision"}:
        params["market_revision"] = {"type": "number", "required": False}
    existing = apollo("mockdb", "endpoint", "list")["endpoints"]
    command = (
        ["update", slug]
        if any(row["slug"] == slug for row in existing)
        else ["create", "--slug", slug]
    )
    apollo(
        "mockdb",
        "endpoint",
        *command,
        "--spec",
        json.dumps(spec),
        "--param-schema",
        json.dumps(params),
    )


endpoint(
    "article",
    dict(
        kind="read",
        collection="articles",
        where=[dict(column="id", op="eq", param="event_id")],
    ),
    {"event_id": {"type": "string", "required": True}},
)
endpoint(
    "snapshot",
    dict(
        kind="read",
        collection="snapshots",
        where=[dict(column=k, op="eq", param=k) for k in ["event_id", "ticker"]],
    ),
    {k: {"type": "string", "required": True} for k in ["event_id", "ticker"]},
)
for operation, name in [
    ("order", "orders"),
    ("review", "reviews"),
    ("decision", "decisions"),
]:
    values = {k: {"param": k} for k in write_fields}
    values.update(
        id={"param": "event_id"}, receipt_id={"value": "MOCK-" + operation.upper()}
    )
    endpoint(
        operation,
        dict(kind="insert", collection=name, values=values),
        {
            k: {
                "type": "number"
                if k == "amount_cents"
                else "boolean"
                if k == "simulated"
                else "string",
                "required": True,
            }
            for k in write_fields
        },
    )
# The service base URL is discovered from the CLI's documented describe result.
print(
    "Created stand-in collections and endpoints. Inspect describe for the runtime base URL."
)
print(json.dumps(apollo("mockdb", "describe"), indent=2)[:3000])
