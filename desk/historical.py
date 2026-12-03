"""Small provenance-backed replay set; never substitutes daily closes for fresh quotes.

The excerpts test narrow business facts, not full-article interpretation. Yahoo's
current historical series may include retrospective split adjustments. This is a
feature/policy replay, not a certified point-in-time archive or return backtest.
"""

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

DIRECTORY = Path(__file__).resolve().parents[1] / "fixtures/historical"


def completed_closes(result, cutoff):
    """Exclude the publication day conservatively because exact release times are unknown."""
    values = result["indicators"]["quote"][0]["close"]
    rows = []
    for timestamp, value in zip(result["timestamp"], values):
        day = datetime.fromtimestamp(timestamp, timezone.utc).date().isoformat()
        if day < cutoff and value is not None:
            rows.append({"date": day, "close": str(value)})
    return sorted(rows, key=lambda row: row["date"])[-20:]


def load_cases():
    cases = []
    for news in json.loads((DIRECTORY / "news.json").read_text()):
        path = DIRECTORY / (news["ticker"].lower() + "-yahoo.json")
        archive = json.loads(path.read_text())
        result = archive["response"]["chart"]["result"][0]
        if result["meta"]["symbol"] != news["ticker"]:
            raise ValueError("Historical symbol mismatch")
        event = dict(news)
        event.update(
            id="historical-" + news["ticker"].lower(),
            desk_id="historical-" + news["ticker"].lower(),
            source="issuer-archive",
            news_mode="historical_excerpt",
            published_at=None,
            timestamp_precision="date",
            quote={
                "ticker": news["ticker"],
                "price": None,
                "as_of": None,
                "mode": "unavailable",
            },
            closes=completed_closes(result, news["publication_date"]),
            history_mode="historical_daily",
            cash_cents=1000000,
            positions={},
            price_source_url=archive["source_url"],
            retrieved_at=archive["retrieved_at"],
            price_archive_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
            expected_order_allowed=False,
        )
        cases.append(event)
    return cases
