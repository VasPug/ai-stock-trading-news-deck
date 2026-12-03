"""Capture each frozen summary once through the existing Apollo CLI and ledger.

No forward prices or expected labels are sent to Apollo. Resume only from saved
successful captures; a failed call is retained and stops the batch for inspection.
"""

import hashlib
import json
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from desk.backtest import read_bars
from desk.evidence import extract_traces, redact
from desk.ledger import Desk
from desk.worker import TRIGGER

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "evidence/experiments/quant-v1/inference"


def main():
    news_path = ROOT / "fixtures/experiments/news.json"
    events = json.loads(news_path.read_text())
    FOLDER.mkdir(parents=True, exist_ok=True)
    desk = Desk(ROOT / ".runtime/desk.sqlite")
    results = []
    for news in events:
        target = FOLDER / (news["id"] + ".json")
        if target.exists():
            capture = json.loads(target.read_text())
            if (
                not capture.get("receipt")
                or capture["news"] != news
                or capture.get("exit_code") != 0
                or not capture.get("response", {}).get("success")
            ):
                raise RuntimeError(
                    "Existing failed or different capture requires inspection"
                )
        else:
            archive = json.loads(
                (
                    ROOT / f"fixtures/experiments/{news['ticker'].lower()}-yahoo.json"
                ).read_text()
            )
            prior = [
                r
                for r in read_bars(archive, news["ticker"])
                if r["date"] < news["publication_date"]
            ][-100:]
            if len(prior) != 100:
                raise ValueError("Missing indicator warmup")
            event = dict(
                news,
                desk_id=news["id"],
                published_at=None,
                closes=prior,
                quote=dict(
                    ticker=news["ticker"], price=None, as_of=None, mode="unavailable"
                ),
                history_mode="historical_daily",
                cash_cents=1000000,
                positions={},
            )
            desk.ingest(event)
            command = [
                "apollo",
                "--json",
                "--no-input",
                "chat",
                TRIGGER,
                "--local",
                ".",
                "--trace",
                "--var",
                "event.id=" + news["id"],
                "--var",
                "event.market_revision=0",
            ]
            start = time.monotonic()
            started_at = datetime.now(timezone.utc).isoformat()
            try:
                proc = subprocess.run(
                    command,
                    cwd=ROOT / "ai-news-desk",
                    capture_output=True,
                    text=True,
                    timeout=120,
                )
                exit_code, stderr = proc.returncode, proc.stderr
                try:
                    payload = json.loads(proc.stdout)
                except ValueError:
                    payload = dict(unparsed=proc.stdout)
                if not isinstance(payload, dict):
                    payload = dict(unparsed=proc.stdout)
            except subprocess.TimeoutExpired as exc:
                exit_code = 124
                stderr = exc.stderr or b""
                stdout = exc.stdout or b""
                stderr = (
                    stderr.decode(errors="replace")
                    if isinstance(stderr, bytes)
                    else stderr
                )
                stdout = (
                    stdout.decode(errors="replace")
                    if isinstance(stdout, bytes)
                    else stdout
                )
                payload = dict(
                    success=False,
                    error=dict(
                        code="CLI_TIMEOUT", message="Apollo exceeded 120 seconds"
                    ),
                    partial_stdout=stdout,
                )
            except OSError as exc:
                exit_code, stderr = 127, str(exc)
                payload = dict(
                    success=False, error=dict(code="CLI_START_FAILED", message=str(exc))
                )
            receipts = desk.decision_history(news["id"], news["ticker"])
            capture = dict(
                news=news,
                request=command,
                started_at=started_at,
                completed_at=datetime.now(timezone.utc).isoformat(),
                input_event=event,
                client_wall_s=time.monotonic() - start,
                exit_code=exit_code,
                response=redact(payload),
                stderr=redact(stderr),
                traces=extract_traces(payload),
                receipt=receipts[-1] if receipts else None,
            )
            target.write_text(json.dumps(capture, indent=2) + "\n")
            if exit_code or not payload.get("success") or not receipts:
                raise RuntimeError(
                    f"Capture failed: {news['id']}; inspect retained evidence"
                )
        results.append(
            dict(
                event_id=news["id"],
                receipt=capture["receipt"],
                capture=str(target.relative_to(ROOT)),
                capture_sha256=hashlib.sha256(target.read_bytes()).hexdigest(),
                client_wall_s=capture["client_wall_s"],
                traces=capture["traces"],
            )
        )
        print(news["id"], capture["receipt"]["interpretation"], flush=True)
    (FOLDER.parent / "interpretations.json").write_text(
        json.dumps(
            dict(
                news_sha256=hashlib.sha256(news_path.read_bytes()).hexdigest(),
                results=results,
            ),
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    main()
