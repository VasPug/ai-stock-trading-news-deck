"""Explicit network refresh; never called by tests or report generation.

Usage: python3 scripts/fetch_profitability_prices.py
Changing these archives changes the report's input hashes. Keep original signal
archives in fixtures/historical untouched.
"""

import argparse
import json
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from desk.backtest import read_bars

DIRECTORY = Path(__file__).resolve().parents[1] / "fixtures/profitability"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--dataset", choices=("profitability", "experiments"), default="profitability"
    )
    args = parser.parse_args()
    directory = DIRECTORY.parent / args.dataset
    directory.mkdir(exist_ok=True)
    start, end = (
        (1688169600, 1735689600)
        if args.dataset == "experiments"
        else (1709251200, 1719792000)
    )
    for symbol in ("NVDA", "MSFT", "AMD", "SPY"):
        # Experiment archive includes 100-session warmup and all 2024 exits.
        url = (
            f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"
            f"?period1={start}&period2={end}&interval=1d&events=div%2Csplits"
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
        path = directory / f"{symbol.lower()}-yahoo.json"
        path.write_text(json.dumps(archive, indent=2) + "\n")
        print(f"Saved {symbol} outcome prices")


if __name__ == "__main__":
    main()
