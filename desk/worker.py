"""One RSS feed, durable deduplication, and Apollo event delivery every 15 minutes.

Queue acknowledgement is not a decision. Policy and interpretation remain in Apollo.
Run once: python3 -m desk.worker --once
Without APOLLO_AGENT_API_KEY this ingests only; it never silently substitutes a source.
"""

import argparse
import hashlib
import html
import json
import os
import re
import sqlite3
import subprocess
import time
import uuid
import xml.etree.ElementTree as ET
from datetime import timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.request import Request, urlopen

from .evidence import redact
from .ledger import Desk

FEED_URL = "https://feeds.bbci.co.uk/news/technology/rss.xml"
EVENT_URL = "https://api-v3.aui.io/apollo-api/messaging/v1/events"
TRIGGER = "Evaluate this news event. Submit a simulated order if eligible. Create a review case if interpretation is uncertain. Record a no-trade or blocked-dependency decision otherwise."


def plain(text):
    return html.unescape(re.sub("<[^>]+>", " ", text or "")).strip()


def parse_feed(data: bytes) -> list:
    """Retain publisher timestamps; a missing or invalid date stays unknown."""
    if len(data) > 2_000_000:
        raise ValueError("Feed exceeds two megabytes")
    if b"<!DOCTYPE" in data.upper() or b"<!ENTITY" in data.upper():
        raise ValueError("XML entities are not allowed")
    result = []
    for item in ET.fromstring(data).findall(".//item"):
        url = (item.findtext("link") or "").strip()
        if not url.startswith(
            (
                "https://www.bbc.com/",
                "https://www.bbc.co.uk/",
                "https://bbc.com/",
                "https://bbc.co.uk/",
            )
        ):
            continue
        key = item.findtext("guid") or url
        event_id = (
            "live-"
            + hashlib.sha256(("bbc-technology:" + key).encode()).hexdigest()[:24]
        )
        try:
            dt = parsedate_to_datetime(item.findtext("pubDate"))
            published = dt.astimezone(timezone.utc).isoformat() if dt.tzinfo else None
        except (TypeError, ValueError, AttributeError):
            published = None
        title = plain(item.findtext("title"))
        description = plain(item.findtext("description"))
        result.append(
            dict(
                id=event_id,
                desk_id="live-demo",
                source="bbc-technology",
                news_mode="live",
                url=url,
                published_at=published,
                title=title,
                body=title + "\n" + description,
                body_kind="rss_excerpt",
                quote=None,
                closes=[],
                history_mode="unavailable",
                cash_cents=1000000,
                positions={},
            )
        )
    return result


class Outbox:
    """Durable event identity and delivery attempts; retries use a fresh Apollo thread."""

    def __init__(self, path, clock=time.time):
        self.path = str(path)
        self.clock = clock
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as db:
            db.execute(
                "CREATE TABLE IF NOT EXISTS outbox(id TEXT PRIMARY KEY,payload TEXT NOT NULL,status TEXT NOT NULL,attempts INTEGER NOT NULL DEFAULT 0,thread_id TEXT,apollo_event_id TEXT,error TEXT)"
            )
            if "last_attempt_at" not in {
                row[1] for row in db.execute("PRAGMA table_info(outbox)")
            }:
                db.execute("ALTER TABLE outbox ADD COLUMN last_attempt_at REAL")

    def connect(self):
        db = sqlite3.connect(self.path)
        db.row_factory = sqlite3.Row
        return db

    def enqueue(self, event):
        with self.connect() as db:
            db.execute(
                "INSERT OR IGNORE INTO outbox(id,payload,status) VALUES (?,?,'pending')",
                (event["id"], json.dumps(event)),
            )

    def pending(self):
        with self.connect() as db:
            return [
                dict(r)
                for r in db.execute(
                    "SELECT * FROM outbox WHERE status IN ('pending','failed','sending') AND attempts<3 ORDER BY id"
                )
            ]

    def get(self, id):
        with self.connect() as db:
            return dict(db.execute("SELECT * FROM outbox WHERE id=?", (id,)).fetchone())

    def begin(self, id):
        thread = "news-" + uuid.uuid4().hex
        with self.connect() as db:
            db.execute(
                "UPDATE outbox SET status='sending',attempts=attempts+1,thread_id=?,last_attempt_at=? WHERE id=?",
                (thread, self.clock(), id),
            )
        return thread

    def fail(self, id, error):
        with self.connect() as db:
            db.execute(
                "UPDATE outbox SET status=CASE WHEN attempts>=3 THEN 'exhausted' ELSE 'failed' END,error=? WHERE id=?",
                (error, id),
            )

    def queued(self, id, event_id, thread_id=None):
        with self.connect() as db:
            db.execute(
                "UPDATE outbox SET status='queued',apollo_event_id=?,thread_id=COALESCE(?,thread_id),error=NULL WHERE id=?",
                (event_id, thread_id, id),
            )


def reconcile(desk: Desk, outbox: Outbox) -> int:
    """A queue ack becomes completed only when an actual decision receipt exists."""
    completed = 0
    with outbox.connect() as queue, desk.connect() as ledger:
        for row in queue.execute(
            "SELECT * FROM outbox WHERE status!='completed'"
        ).fetchall():
            receipt = ledger.execute(
                "SELECT receipt FROM decisions WHERE event_id=?", (row["id"],)
            ).fetchone()
            if receipt:
                queue.execute(
                    "UPDATE outbox SET status='completed',error=NULL WHERE id=?",
                    (row["id"],),
                )
                completed += 1
            elif (
                row["status"] in {"queued", "sending"}
                and row["last_attempt_at"] is not None
                and outbox.clock() - row["last_attempt_at"] >= 900
            ):
                queue.execute(
                    "UPDATE outbox SET status=?,error='No decision receipt within 15 minutes' WHERE id=?",
                    ("exhausted" if row["attempts"] >= 3 else "failed", row["id"]),
                )
    return completed


def deliver_cli(event_id, evidence_dir=Path("evidence/worker")):
    """Supported CLI transport for a private draft; retain the actual runtime trace."""
    started = time.monotonic()
    root = Path(__file__).resolve().parents[1]
    process = subprocess.run(
        [
            "apollo",
            "--json",
            "chat",
            TRIGGER,
            "--local",
            ".",
            "--var",
            "event.id=" + event_id,
            "--var",
            "event.market_revision=0",
            "--trace",
        ],
        cwd=root / "ai-news-desk",
        capture_output=True,
        text=True,
        timeout=90,
        check=False,
    )
    payload = json.loads(process.stdout)
    evidence_dir.mkdir(parents=True, exist_ok=True)
    record = {
        "event_id": event_id,
        "client_wall_s": time.monotonic() - started,
        "response": redact(payload),
        "exit_code": process.returncode,
    }
    (evidence_dir / (uuid.uuid4().hex + ".json")).write_text(
        json.dumps(record, indent=2) + "\n"
    )
    if process.returncode or not payload.get("success"):
        raise RuntimeError("Apollo CLI delivery failed; inspect saved evidence")
    return payload["data"]["thread_id"]


def run_once(
    desk: Desk, outbox: Outbox, key=None, transport="events", limit=None
) -> dict:
    """Fetch one live feed, enqueue unseen articles and deliver pending envelopes."""
    req = Request(FEED_URL, headers={"User-Agent": "AI-News-Desk-private-demo/1.0"})
    with urlopen(req, timeout=15) as response:
        data = response.read(2_000_001)
    events = parse_feed(data)
    completed = reconcile(desk, outbox)
    for event in events:
        # Use the first immutable version of a publisher item; revised stories require a new event.
        try:
            desk.event(event["id"])
        except ValueError:
            desk.ingest(event)
        outbox.enqueue(event)
    sent = 0
    failed = 0
    if key or transport == "cli":
        for row in outbox.pending()[:limit]:
            thread = outbox.begin(row["id"])
            if transport == "cli":
                try:
                    actual_thread = deliver_cli(row["id"])
                    outbox.queued(row["id"], None, thread_id=actual_thread)
                    sent += 1
                except (
                    OSError,
                    ValueError,
                    RuntimeError,
                    subprocess.TimeoutExpired,
                ) as exc:
                    outbox.fail(row["id"], type(exc).__name__)
                    failed += 1
                continue
            payload = {
                "thread_id": thread,
                "text": TRIGGER,
                "agent_variables": {
                    "event.id": row["id"],
                    "event.market_revision": 0,
                    "event.envelope": row["payload"],
                },
            }
            request = Request(
                EVENT_URL,
                data=json.dumps(payload).encode(),
                headers={"Content-Type": "application/json", "x-agent-api-key": key},
            )
            try:
                with urlopen(request, timeout=20) as response:
                    result = json.load(response)
                    if response.status != 202 or not result.get("event_id"):
                        raise ValueError("Missing queue acknowledgement")
                outbox.queued(row["id"], result["event_id"])
                sent += 1
            except Exception as exc:
                outbox.fail(row["id"], type(exc).__name__)
                failed += 1
    return dict(
        feed_mode="live",
        market_mode="unavailable",
        articles=len(events),
        queued=sent,
        delivery_failures=failed,
        delivery_mode="cli"
        if transport == "cli"
        else "events_api"
        if key
        else "ingest_only",
        completed_decisions=completed + reconcile(desk, outbox),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--once", action="store_true")
    parser.add_argument("--transport", choices=["events", "cli"], default="events")
    parser.add_argument(
        "--limit", type=int, help="Maximum pending articles delivered per poll"
    )
    args = parser.parse_args()
    desk = Desk(os.getenv("DESK_DB", ".runtime/desk.sqlite"))
    outbox = Outbox(os.getenv("OUTBOX_DB", ".runtime/outbox.sqlite"))
    while True:
        try:
            print(
                json.dumps(
                    run_once(
                        desk,
                        outbox,
                        os.getenv("APOLLO_AGENT_API_KEY"),
                        args.transport,
                        args.limit,
                    )
                ),
                flush=True,
            )
        except Exception as exc:
            print(
                json.dumps(
                    {
                        "feed_mode": "live",
                        "status": "failed_dependency",
                        "error": type(exc).__name__,
                    }
                ),
                flush=True,
            )
        if args.once:
            return
        time.sleep(900)


if __name__ == "__main__":
    main()
