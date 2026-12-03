# Runbook

Python 3.9+; runtime code uses the standard library. Work from the repository root unless a command says otherwise.

## Offline checks

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements-dev.txt
make check
```

`make check` runs tests, Ruff, and reproducibility checks for the generated profit and experiment reports. It makes no Apollo or live news calls.

## Local desk and Apollo

Keep credentials and mutable files in ignored `.runtime/`. Generate a token once, then start the loopback service:

```sh
mkdir -p .runtime
python3 -c 'import secrets,pathlib; p=pathlib.Path(".runtime/desk-token"); p.exists() or (p.write_text(secrets.token_urlsafe(32)),p.chmod(0o600))'
DESK_TOKEN="$(cat .runtime/desk-token)" DESK_FIXTURE_SESSIONS=.runtime/sessions python3 -m desk.service
```

Point `ai-news-desk/bundle/src/connections.yaml` at an HTTPS endpoint for this service. Its checked-in temporary tunnel may be unavailable. In a separate shell at `ai-news-desk/`, run `apollo login`, put the same token in `apollo vault set DESK_TOKEN` via stdin, then run `apollo validate`. Tested platform: CLI 0.1.122, Beta engine 0.11.24.

```sh
apollo chat 'Evaluate this news event. Submit a simulated order if eligible. Create a review case if interpretation is uncertain. Record a no-trade or blocked-dependency decision otherwise.' --local . --caller accepted --trace
```

Direct host calls must supply both `event.id` and `event.market_revision=0`. Only a trusted provider update may advance the revision.

## Worker and evidence

From the repository root:

```sh
python3 -m desk.worker --once --transport cli --limit 3
python3 -m desk.worker --transport cli --limit 3
```

Run one worker per outbox. Continuous mode polls every 15 minutes; stop with Ctrl-C. A queue acknowledgment is only delivery: completion requires a persisted ledger receipt. Three failed attempts exhaust an item for inspection. The Events API transport has local tests but has not been live verified; without `APOLLO_AGENT_API_KEY`, it ingests only.

To reproduce the changing-evidence demo, run `python3 scripts/demo_adaptation.py` with the authenticated service, tunnel, and Apollo login active. To rebuild evidence summaries, run `python3 scripts/report_adaptation.py` and `python3 scripts/report_evidence.py`. The demo uses synthetic market data. The trusted update adapter does not fetch live quotes automatically.

`python3 scripts/package_submission.py` creates an allowlisted ZIP under ignored `artifacts/`. It excludes tokens, mutable databases, and vendor scaffolding. [Reviewer guide](submission-guide.md).
