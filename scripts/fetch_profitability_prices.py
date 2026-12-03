"""Explicit network refresh; never called by tests or report generation.

Usage: python3 scripts/fetch_profitability_prices.py
Changing these archives changes the report's input hashes. Keep original signal
archives in fixtures/historical untouched.
"""

import json
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from desk.backtest import read_bars

DIRECTORY = Path(__file__).resolve().parents[1] / "fixtures/profitability"


def main():
    DIRECTORY.mkdir(exist_ok=True)
    for symbol in ("NVDA", "MSFT", "AMD", "SPY"):
        # March 1 through June 30, 2024: covers pre-event and all exit horizons.
        url = (
            f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"
            "?period1=1709251200&period2=1719792000&interval=1d&events=div%2Csplits"
        )
        request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(request, timeout=30) as response:
            payload = json.load(response)
        archive = dict(
            source_url=url,
            retrieved_at=datetime.now(timezone.utc).isoformat(),
            response=payload,
        )
        read_bars(archive, symbol)
        path = DIRECTORY / f"{symbol.lower()}-yahoo.json"
        path.write_text(json.dumps(archive, indent=2) + "\n")
        print(f"Saved {symbol} outcome prices")


if __name__ == "__main__":
    main()
