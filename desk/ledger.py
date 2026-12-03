"""Atomic reservation ledger. Integer cents; immutable evidence; no fills or real orders."""

import json
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path

from .fixtures import WATCHLIST, stamp

VERSION = "1.0.0"
ORDER_CENTS = 10000
ALLOWED_SOURCES = {"synthetic-wire", "bbc-technology"}


class GuardError(ValueError):
    pass


def instant(value):
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return dt.astimezone(timezone.utc) if dt.tzinfo else None
    except (AttributeError, ValueError, TypeError):
        return None


def fresh(value, now, seconds):
    dt = instant(value)
    return dt is not None and 0 <= (now - dt).total_seconds() <= seconds


def number(value):
    try:
        d = Decimal(str(value))
        return d if d.is_finite() else None
    except (ValueError, InvalidOperation):
        return None


class Desk:
    def __init__(self, path, clock=None):
        self.path = str(path)
        self.clock = clock or (lambda: datetime.now(timezone.utc))
        Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as db:
            db.executescript("""
            PRAGMA journal_mode=WAL;
            CREATE TABLE IF NOT EXISTS events(id TEXT PRIMARY KEY, payload TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS accounts(id TEXT PRIMARY KEY, cash_cents INTEGER NOT NULL CHECK(cash_cents>=0), reserved_cents INTEGER NOT NULL DEFAULT 0 CHECK(reserved_cents>=0 AND reserved_cents<=cash_cents), positions TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS decisions(event_id TEXT NOT NULL, ticker TEXT NOT NULL, receipt TEXT NOT NULL, PRIMARY KEY(event_id,ticker));
            CREATE TABLE IF NOT EXISTS reviews(event_id TEXT NOT NULL, ticker TEXT NOT NULL, receipt TEXT NOT NULL, PRIMARY KEY(event_id,ticker));
            CREATE TABLE IF NOT EXISTS orders(event_id TEXT NOT NULL, ticker TEXT NOT NULL, desk_id TEXT NOT NULL, amount_cents INTEGER NOT NULL CHECK(amount_cents=10000), receipt TEXT NOT NULL, PRIMARY KEY(event_id,ticker));
            CREATE TABLE IF NOT EXISTS market_updates(event_id TEXT NOT NULL, revision INTEGER NOT NULL, update_id TEXT NOT NULL, payload TEXT NOT NULL, PRIMARY KEY(event_id,revision), UNIQUE(event_id,update_id));
            CREATE TABLE IF NOT EXISTS decision_history(sequence INTEGER PRIMARY KEY AUTOINCREMENT, receipt_id TEXT UNIQUE NOT NULL, event_id TEXT NOT NULL, ticker TEXT NOT NULL, receipt TEXT NOT NULL);
            """)

    def connect(self):
        db = sqlite3.connect(self.path, timeout=15)
        db.row_factory = sqlite3.Row
        return db

    @contextmanager
    def transaction(self):
        db = self.connect()
        try:
            db.execute("BEGIN IMMEDIATE")
            yield db
            db.commit()
        except BaseException:
            db.rollback()
            raise
        finally:
            db.close()

    def seed(self, events):
        for event in events:
            self.ingest(event)

    def ingest(self, event):
        payload = json.dumps(event, sort_keys=True)
        with self.transaction() as db:
            old = db.execute(
                "SELECT payload FROM events WHERE id=?", (event["id"],)
            ).fetchone()
            if old:
                if old[0] != payload:
                    raise GuardError(
                        "Event identity already has different immutable evidence"
                    )
                return
            db.execute("INSERT INTO events VALUES (?,?)", (event["id"], payload))
            db.execute(
                "INSERT OR IGNORE INTO accounts(id,cash_cents,positions) VALUES (?,?,?)",
                (
                    event["desk_id"],
                    event.get("cash_cents", 1000000),
                    json.dumps(event.get("positions", {})),
                ),
            )

    def event(self, event_id, db=None):
        if db is None:
            with self.connect() as conn:
                return self.event(event_id, conn)
        row = db.execute(
            "SELECT payload FROM events WHERE id=?", (event_id,)
        ).fetchone()
        if not row:
            raise GuardError("Unknown event")
        return json.loads(row[0])

    def article(self, event_id):
        e = self.event(event_id)
        return {
            k: e.get(k)
            for k in [
                "id",
                "title",
                "body",
                "source",
                "url",
                "published_at",
                "news_mode",
            ]
        }

    def account(self, desk_id, db=None):
        if db is None:
            with self.connect() as conn:
                return self.account(desk_id, conn)
        row = db.execute("SELECT * FROM accounts WHERE id=?", (desk_id,)).fetchone()
        if not row:
            raise GuardError("Missing fictional portfolio")
        r = dict(row)
        r["positions"] = json.loads(r["positions"])
        return r

    def orders(self, desk_id):
        with self.connect() as db:
            return [
                json.loads(r[0])
                for r in db.execute(
                    "SELECT receipt FROM orders WHERE desk_id=?", (desk_id,)
                )
            ]

    def snapshot(self, event_id, ticker, db=None):
        if db is None:
            with self.connect() as conn:
                return self.snapshot(event_id, ticker, conn)
        e = self.event(event_id, db)
        update = db.execute(
            "SELECT revision,payload FROM market_updates WHERE event_id=? ORDER BY revision DESC LIMIT 1",
            (event_id,),
        ).fetchone()
        revision = update["revision"] if update else 0
        if update:
            e.update(json.loads(update["payload"]))
            e.pop("dependency_fault", None)
        now = self.clock()
        if e.get("dependency_fault") == "timeout":
            raise TimeoutError("Intentional market dependency timeout")
        a = self.account(e["desk_id"], db)
        q = e.get("quote") or {}
        price = number(q.get("price"))
        quote_ok = (
            q.get("ticker") == ticker
            and price is not None
            and price > 0
            and fresh(q.get("as_of"), now, 900)
        )
        rows = e.get("closes") or []
        dates = [r.get("date") for r in rows]
        closes = []
        history_ok = len(set(dates)) == len(dates)
        for r in rows:
            try:
                day = datetime.strptime(r["date"], "%Y-%m-%d").date()
            except (KeyError, TypeError, ValueError):
                history_ok = False
                continue
            value = number(r.get("close"))
            if value is None or value <= 0:
                history_ok = False
                continue
            if day < now.date():
                closes.append((day, value))
        closes = sorted(closes, reverse=True)[:20]
        history_ok = history_ok and len(closes) >= 20 and q.get("ticker") == ticker
        sma5 = sum((v for _, v in closes[:5]), Decimal(0)) / 5 if history_ok else None
        sma20 = sum((v for _, v in closes), Decimal(0)) / 20 if history_ok else None
        valuation_ok = True
        total = Decimal(a["cash_cents"])
        exposure = Decimal(0)
        for symbol, p in a["positions"].items():
            qty = number(p.get("quantity"))
            mark = number(p.get("price"))
            if (
                qty is None
                or qty < 0
                or mark is None
                or mark <= 0
                or not fresh(p.get("as_of"), now, 900)
            ):
                valuation_ok = False
                continue
            amount = qty * mark * 100
            total += amount
            if symbol == ticker:
                exposure += amount
        pending = db.execute(
            "SELECT COALESCE(SUM(amount_cents),0) FROM orders WHERE desk_id=? AND ticker=?",
            (e["desk_id"], ticker),
        ).fetchone()[0]
        exposure += pending
        rules = dict(
            watchlist=ticker in WATCHLIST,
            trusted_source=e.get("source") in ALLOWED_SOURCES,
            news_fresh=fresh(e.get("published_at"), now, 86400),
            history_complete=history_ok,
            trend_up=history_ok and sma5 > sma20,
            quote_fresh=quote_ok,
            cash_sufficient=a["cash_cents"] - a["reserved_cents"] >= ORDER_CENTS,
            valuation_complete=valuation_ok,
            exposure_ok=valuation_ok and exposure + ORDER_CENTS <= total / 10,
        )
        return dict(
            event_id=event_id,
            market_revision=revision,
            ticker=ticker,
            **rules,
            close_count=len(closes),
            sma5=str(sma5) if sma5 is not None else None,
            sma20=str(sma20) if sma20 is not None else None,
            available_cents=a["cash_cents"] - a["reserved_cents"],
            marked_value_cents=str(total) if valuation_ok else None,
            exposure_cents=str(exposure) if valuation_ok else None,
            quote_as_of=q.get("as_of"),
            evaluated_at=stamp(now),
            published_at=e.get("published_at"),
            quote_mode=q.get("mode", "unavailable"),
            history_mode=e.get("history_mode", "unavailable"),
            news_mode=e.get("news_mode", "unavailable"),
            rules=rules,
        )

    def _existing(self, db, event_id, ticker):
        row = db.execute(
            "SELECT receipt FROM decisions WHERE event_id=? AND ticker=?",
            (event_id, ticker),
        ).fetchone()
        return json.loads(row[0]) if row else None

    def refresh_market(self, event_id, update_id, quote, closes, history_mode):
        """Trusted adapter/operator API, never exposed to the agent or caller over HTTP.

        Append evidence without changing the article. A fresh quote does not grant
        eligibility: Apollo and the commit guard still evaluate every rule.
        """
        if not update_id or history_mode not in {"mocked", "live", "historical_daily"}:
            raise GuardError("A named update and explicit source mode are required")
        price = number(quote.get("price"))
        if (
            quote.get("ticker") not in WATCHLIST
            or price is None
            or price <= 0
            or not fresh(quote.get("as_of"), self.clock(), 900)
        ):
            raise GuardError("Market update needs a valid fresh quote")
        payload = json.dumps(
            dict(quote=quote, closes=closes, history_mode=history_mode), sort_keys=True
        )
        with self.transaction() as db:
            event = self.event(event_id, db)
            old_ticker = (event.get("quote") or {}).get("ticker")
            if old_ticker and old_ticker != quote["ticker"]:
                raise GuardError("Market update cannot change the instrument")
            prior = db.execute(
                "SELECT revision,payload FROM market_updates WHERE event_id=? AND update_id=?",
                (event_id, update_id),
            ).fetchone()
            if prior:
                if prior["payload"] != payload:
                    raise GuardError("Update identity has different evidence")
                return prior["revision"]
            revision = db.execute(
                "SELECT COALESCE(MAX(revision),0)+1 FROM market_updates WHERE event_id=?",
                (event_id,),
            ).fetchone()[0]
            db.execute(
                "INSERT INTO market_updates VALUES (?,?,?,?)",
                (event_id, revision, update_id, payload),
            )
            return revision

    def decision_history(self, event_id, ticker):
        with self.connect() as db:
            return [
                json.loads(row[0])
                for row in db.execute(
                    "SELECT receipt FROM decision_history WHERE event_id=? AND ticker=? ORDER BY sequence",
                    (event_id, ticker),
                )
            ]

    def _prior_for_evaluation(self, db, event_id, ticker):
        prior = self._existing(db, event_id, ticker)
        if prior and prior["outcome"] == "blocked_dependency":
            revision = db.execute(
                "SELECT COALESCE(MAX(revision),0) FROM market_updates WHERE event_id=?",
                (event_id,),
            ).fetchone()[0]
            if revision > prior.get("snapshot", {}).get("market_revision", 0):
                return None
        return prior

    def _save_decision(self, db, event_id, ticker, receipt):
        old = self._existing(db, event_id, ticker)
        for row in [old, receipt]:
            if row:
                db.execute(
                    "INSERT OR IGNORE INTO decision_history(receipt_id,event_id,ticker,receipt) VALUES (?,?,?,?)",
                    (row["receipt_id"], event_id, ticker, json.dumps(row)),
                )
        db.execute(
            "INSERT OR REPLACE INTO decisions VALUES (?,?,?)",
            (event_id, ticker, json.dumps(receipt)),
        )

    def _receipt(self, event, body, outcome, snapshot):
        return dict(
            receipt_id=str(uuid.uuid4()),
            event_id=event["id"],
            ticker=body["ticker"],
            outcome=outcome,
            evidence=body.get("evidence", ""),
            reason=body.get("reason", ""),
            event_type=body.get("event_type", "unspecified"),
            interpretation=body.get("sentiment", "unspecified"),
            source_url=event["url"],
            source=event["source"],
            article_published_at=event.get("published_at"),
            recorded_at=stamp(self.clock()),
            program_version=VERSION,
            market_revision=snapshot.get("market_revision", 0),
            simulation=True,
            snapshot=snapshot,
        )

    def _validate_body(self, body):
        if body.get("program_version") != VERSION:
            raise GuardError("Program version mismatch")
        if not isinstance(body.get("ticker"), str) or not body["ticker"]:
            raise GuardError("Ticker required")
        if not isinstance(body.get("evidence", ""), str):
            raise GuardError("Supporting evidence must be text")

    @staticmethod
    def _check_revision(body, snapshot):
        if (
            "market_revision" in body
            and body["market_revision"] != snapshot["market_revision"]
        ):
            raise GuardError("Attempt does not match the current market revision")

    def submit_order(self, body):
        self._validate_body(body)
        if (
            body.get("amount_cents", ORDER_CENTS) != ORDER_CENTS
            or body.get("simulated", True) is not True
        ):
            raise GuardError("Only simulated USD 100 reservations are supported")
        with self.transaction() as db:
            e = self.event(body["event_id"], db)
            old = self._prior_for_evaluation(db, e["id"], body["ticker"])
            if old:
                return old
            evidence = body.get("evidence", "")
            if (
                body.get("sentiment") != "favorable"
                or len(evidence.strip()) < 12
                or evidence not in e["body"]
            ):
                raise GuardError(
                    "A favorable attributed interpretation with an exact supporting passage is required"
                )
            snap = self.snapshot(e["id"], body["ticker"], db)
            self._check_revision(body, snap)
            failed = [k for k, v in snap["rules"].items() if v is not True]
            if failed:
                raise GuardError("Order refused: " + ", ".join(failed))
            r = self._receipt(e, body, "simulated_order_accepted", snap)
            r["reserved_cents"] = ORDER_CENTS
            payload = json.dumps(r)
            db.execute(
                "INSERT INTO orders VALUES (?,?,?,?,?)",
                (e["id"], body["ticker"], e["desk_id"], ORDER_CENTS, payload),
            )
            db.execute(
                "UPDATE accounts SET reserved_cents=reserved_cents+? WHERE id=?",
                (ORDER_CENTS, e["desk_id"]),
            )
            self._save_decision(db, e["id"], body["ticker"], r)
            return r

    def record(self, body, review=False):
        self._validate_body(body)
        outcome = body.get("outcome")
        if outcome not in (
            {"review_required"} if review else {"no_trade", "blocked_dependency"}
        ):
            raise GuardError("Invalid decision outcome for this capability")
        with self.transaction() as db:
            e = self.event(body["event_id"], db)
            old = self._prior_for_evaluation(db, e["id"], body["ticker"])
            if old:
                return old
            try:
                snap = self.snapshot(e["id"], body["ticker"], db)
            except TimeoutError:
                snap = {
                    "market_revision": 0,
                    "dependency_error": "market timeout",
                    "rules": {"market_available": False},
                }
            self._check_revision(body, snap)
            r = self._receipt(e, body, outcome, snap)
            payload = json.dumps(r)
            self._save_decision(db, e["id"], body["ticker"], r)
            if review:
                db.execute(
                    "INSERT INTO reviews VALUES (?,?,?)",
                    (e["id"], body["ticker"], payload),
                )
            return r

    def void_simulation(self, event_id, ticker):
        """Operator-only local undo; keep a tombstone so a retry cannot recreate an order."""
        with self.transaction() as db:
            previous = self._existing(db, event_id, ticker)
            if not previous:
                raise GuardError("No recorded simulation to void")
            if previous["outcome"] == "simulation_voided":
                return previous
            order = db.execute(
                "SELECT * FROM orders WHERE event_id=? AND ticker=?", (event_id, ticker)
            ).fetchone()
            if order:
                db.execute(
                    "UPDATE accounts SET reserved_cents=reserved_cents-? WHERE id=?",
                    (order["amount_cents"], order["desk_id"]),
                )
                db.execute(
                    "DELETE FROM orders WHERE event_id=? AND ticker=?",
                    (event_id, ticker),
                )
            result = dict(
                previous,
                outcome="simulation_voided",
                voided_at=stamp(self.clock()),
                previous_receipt=previous,
            )
            payload = json.dumps(result)
            db.execute(
                "UPDATE decisions SET receipt=? WHERE event_id=? AND ticker=?",
                (payload, event_id, ticker),
            )
            db.execute(
                "DELETE FROM reviews WHERE event_id=? AND ticker=?", (event_id, ticker)
            )
            return result
