# Local operation and reproduction

## Tests

Run `make check` in a virtual environment with `requirements-dev.txt` installed. Tests use temporary SQLite databases and loopback HTTP servers. They do not call Apollo, GitHub or live news providers.

## Desk service

Run from the repository root. Keep credentials and mutable state under ignored `.runtime/`. To generate a token only if one does not already exist:

```sh
mkdir -p .runtime
python3 -c 'import secrets,pathlib; p=pathlib.Path(".runtime/desk-token"); p.exists() or (p.write_text(secrets.token_urlsafe(32)),p.chmod(0o600))'
DESK_TOKEN="$(cat .runtime/desk-token)" DESK_FIXTURE_SESSIONS=.runtime/sessions python3 -m desk.service
```

Synthetic cases are seeded lazily into an isolated database per conversation. Live/archive events use shared storage. The service binds loopback and requires bearer authentication even behind a tunnel. Expose only this API with HTTPS; configure `ai-news-desk/bundle/src/connections.yaml` to the host. The checked-in demonstration tunnel is temporary and may be unavailable on another machine.

Inside `ai-news-desk`, authenticate with `apollo login` and store the same token with `apollo vault set DESK_TOKEN` via stdin. Never copy credentials into YAML. Tested platform: CLI 0.1.122, Beta engine 0.11.24.

```sh
cd ai-news-desk
apollo login
apollo validate
apollo chat 'Evaluate this news event. Submit a simulated order if eligible. Create a review case if interpretation is uncertain. Record a no-trade or blocked-dependency decision otherwise.' --local . --caller accepted --trace
```

Test identities supply `event.id` and `event.market_revision=0`. Direct host calls must supply both. Only trusted provider updates advance the revision; conversational claims do not.

## Worker

From the repository root:

```sh
python3 -m desk.worker --once --transport cli --limit 3
python3 -m desk.worker --transport cli --limit 3
```

The second command polls every 15 minutes; Ctrl-C stops it. Use one worker per outbox. CLI delivery runs the private draft using existing login and saves traces in `evidence/worker/`. A queue acknowledgement does not establish completion: a persistent decision receipt does. Three delivery attempts exhaust an item for operator inspection.

The Events API transport is implemented but not live-verified. It requires a tested live revision and `APOLLO_AGENT_API_KEY`. Without a key, `--transport events` explicitly runs ingestion only. Live market data stays unavailable and is never replaced with fixtures.

## Evaluations

```sh
python3 scripts/demo_adaptation.py
python3 scripts/report_adaptation.py
python3 scripts/report_evidence.py
```

The demo needs the service/tunnel and Apollo login. It seeds a fresh event, captures every turn, appends a trusted synthetic market update, and asserts actual ledger effects. Failed runs remain alongside successful ones. The current adapter does not fetch new live market snapshots automatically.

Native regression uses separate Apollo mockdb stand-ins. After `apollo mockdb provision`, `python3 scripts/provision_sandbox.py` seeds those stand-ins via the CLI and uses the CLI-managed mockdb runtime key for the vault. It never establishes multi-record transaction guarantees. Run `apollo evaluate` first if the platform requires exploratory evaluation for the current program, then `apollo regress`, check `--status`, and `--pull` the evidence. Details: [evaluation specification](evaluation-spec.md).

The local operator method `Desk.void_simulation(event_id, ticker)` releases a fictional reservation while keeping a terminal tombstone. It is not exposed to Apollo or over HTTP. Never edit a committed receipt to make an evaluation pass.

## Package

`python3 scripts/package_submission.py` creates an allowlisted ZIP under ignored `artifacts/`. It excludes mutable databases, tokens, vendor scaffolding and `secrets.yaml`. [Submission guide](submission-guide.md) lists the evidence reviewers should inspect. Nothing is emailed automatically.
