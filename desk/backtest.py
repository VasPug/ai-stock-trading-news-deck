"""Offline hypothetical price-return scoring, separate from the live order ledger."""

from datetime import date, datetime, timezone
from decimal import Decimal, InvalidOperation


def _number(value, positive=False):
    try:
        result = Decimal(str(value))
    except InvalidOperation as exc:
        raise ValueError("Invalid numeric input") from exc
    if not result.is_finite() or (positive and result <= 0):
        raise ValueError("Non-finite or nonpositive price/capital")
    return result


def _validate_bars(rows):
    dates = [row["date"] for row in rows]
    if dates != sorted(set(dates)):
        raise ValueError("Daily bars must be unique and chronological")
    for row in rows:
        date.fromisoformat(row["date"])
        for field in ("open", "close"):
            _number(row[field], positive=True)
    return rows


def read_bars(archive, symbol):
    """Read one Yahoo archive without filling gaps or applying splits twice."""
    result = archive["response"]["chart"]["result"][0]
    if result["meta"]["symbol"] != symbol:
        raise ValueError("Outcome price symbol mismatch")
    quote = result["indicators"]["quote"][0]
    timestamps = result["timestamp"]
    if not len(timestamps) == len(quote["open"]) == len(quote["close"]):
        raise ValueError("Misaligned outcome price arrays")
    return _validate_bars(
        [
            {
                "date": datetime.fromtimestamp(t, timezone.utc).date().isoformat(),
                "open": opening,
                "close": closing,
            }
            for t, opening, closing in zip(timestamps, quote["open"], quote["close"])
        ]
    )


def select_signals(cases, receipts):
    """Freeze signals from original Apollo judgments and pre-publication inputs."""
    by_id = {r["receipt"]["event_id"]: r["receipt"] for r in receipts}
    if len(by_id) != len(receipts) or set(by_id) != {c["id"] for c in cases}:
        raise ValueError("Receipts must match every case exactly once")
    if len({c["id"] for c in cases}) != len(cases):
        raise ValueError("Duplicate historical case")
    signals = []
    for case in cases:
        receipt = by_id[case["id"]]
        if receipt["ticker"] != case["ticker"]:
            raise ValueError("Receipt ticker mismatch")
        date.fromisoformat(case["publication_date"])
        rows = case["closes"]
        dates = [r["date"] for r in rows]
        if (
            len(rows) != 20
            or dates != sorted(set(dates))
            or any(d >= case["publication_date"] for d in dates)
        ):
            raise ValueError("Need 20 unique strictly pre-publication closes")
        values = [_number(r["close"], positive=True) for r in rows]
        sma5, sma20 = sum(values[-5:]) / 5, sum(values) / 20
        interpretation = receipt["interpretation"]
        selected = interpretation == "favorable" and sma5 > sma20
        signals.append(
            dict(
                event_id=case["id"],
                ticker=case["ticker"],
                publication_date=case["publication_date"],
                interpretation=interpretation,
                observed_outcome=receipt["outcome"],
                selected=selected,
                sma5=float(sma5),
                sma20=float(sma20),
                reason=(
                    "favorable and uptrend"
                    if selected
                    else "interpretation is not favorable"
                    if interpretation != "favorable"
                    else "SMA5 does not exceed SMA20"
                ),
            )
        )
    return signals


def replay(
    events,
    prices,
    horizon=5,
    slippage_bps=10,
    fee=0.01,
    initial_cash=10000,
    session_dates=None,
):
    """Score $100 entries with daily marking; reject incomplete or infeasible runs.

    Entry is the next session open after publication; exit is the horizon-th
    session close, counting entry as session one. Costs do not change notional.
    Cash/exposure checks run at each open before same-day closing proceeds.
    Pass a shared session calendar to detect missing full bars; without it the
    caller asserts that each ticker's supplied calendar is complete.
    """
    if isinstance(horizon, bool) or not isinstance(horizon, int) or horizon < 1:
        raise ValueError("Holding period must be a positive integer")
    slip, commission = _number(slippage_bps) / 10000, _number(fee)
    capital = _number(initial_cash, positive=True)
    if not 0 <= slip < 1 or commission < 0:
        raise ValueError("Invalid trading costs")
    if len({e["event_id"] for e in events}) != len(events):
        raise ValueError("Duplicate event ID")
    if session_dates is not None:
        if session_dates != sorted(set(session_dates)):
            raise ValueError("Session calendar must be unique and chronological")
        for day in session_dates:
            date.fromisoformat(day)
    trades, calendars = [], {}
    notional = Decimal(100)
    for event in sorted(events, key=lambda e: (e["publication_date"], e["event_id"])):
        date.fromisoformat(event["publication_date"])
        ticker = event["ticker"]
        if ticker not in prices:
            raise ValueError(f"Missing price archive: {ticker}")
        rows = _validate_bars(prices[ticker])
        calendars[ticker] = {r["date"]: r for r in rows}
        dates = session_dates if session_dates is not None else list(calendars[ticker])
        required = [d for d in dates if d > event["publication_date"]][:horizon]
        try:
            future = [calendars[ticker][d] for d in required]
        except KeyError as exc:
            raise ValueError(f"Missing required session: {event['event_id']}") from exc
        if len(future) < horizon:
            raise ValueError(f"Incomplete forward horizon: {event['event_id']}")
        entry, end = future[0], future[horizon - 1]
        opening, closing = _number(entry["open"]), _number(end["close"])
        units = notional / (opening * (1 + slip))
        proceeds = units * closing * (1 - slip) - commission
        gross = notional * (closing / opening - 1)
        net = proceeds - notional - commission
        trades.append(
            dict(
                event_id=event["event_id"],
                ticker=ticker,
                entry_date=entry["date"],
                exit_date=end["date"],
                entry_open=opening,
                exit_close=closing,
                units=units,
                notional_usd=notional,
                gross_pnl_usd=gross,
                net_pnl_usd=net,
                trading_cost_usd=gross - net,
                return_pct=net / notional * 100,
            )
        )

    cash, peak, max_drawdown = capital, capital, Decimal(0)
    active, curve = [], [{"date": None, "equity_usd": capital}]
    days = sorted({d for rows in calendars.values() for d in rows})
    if trades:
        days = [
            d
            for d in days
            if min(t["entry_date"] for t in trades)
            <= d
            <= max(t["exit_date"] for t in trades)
        ]
    for day in days:
        entries = [t for t in trades if t["entry_date"] == day]
        for trade in entries:
            try:
                marks = [
                    (t, t["units"] * _number(calendars[t["ticker"]][day]["open"]))
                    for t in active
                ]
            except KeyError as exc:
                raise ValueError("Missing open mark for active position") from exc
            equity = cash + sum(value for _, value in marks)
            exposure = sum(
                value for t, value in marks if t["ticker"] == trade["ticker"]
            )
            if cash < notional + commission or exposure + notional > equity / 10:
                raise ValueError("Replay exceeds cash or 10% ticker exposure limit")
            cash -= notional + commission
            active.append(trade)
        for trade in list(active):
            if trade["exit_date"] == day:
                cash += notional + commission + trade["net_pnl_usd"]
                active.remove(trade)
        try:
            equity = cash + sum(
                t["units"] * _number(calendars[t["ticker"]][day]["close"])
                for t in active
            )
        except KeyError as exc:
            raise ValueError("Missing close mark for active position") from exc
        peak = max(peak, equity)
        max_drawdown = max(max_drawdown, (peak - equity) / peak * 100)
        curve.append({"date": day, "equity_usd": equity})

    net = sum((t["net_pnl_usd"] for t in trades), Decimal(0))
    gross = sum((t["gross_pnl_usd"] for t in trades), Decimal(0))
    wins = sum((max(Decimal(0), t["net_pnl_usd"]) for t in trades), Decimal(0))
    losses = -sum((min(Decimal(0), t["net_pnl_usd"]) for t in trades), Decimal(0))
    # Fractional units introduce Decimal rounding well below a cent.
    if abs(cash - capital - net) > Decimal("1e-18"):
        raise ValueError("Portfolio cash does not reconcile")
    return dict(
        trade_count=len(trades),
        gross_pnl_usd=float(gross),
        net_pnl_usd=float(net),
        trading_cost_usd=float(gross - net),
        initial_cash_usd=float(capital),
        ending_equity_usd=float(cash),
        deployed_usd=float(notional * len(trades)),
        return_on_initial_capital_pct=float(net / capital * 100),
        return_on_deployed_pct=float(net / (notional * len(trades)) * 100)
        if trades
        else None,
        win_rate_pct=100 * sum(t["net_pnl_usd"] > 0 for t in trades) / len(trades)
        if trades
        else None,
        profit_factor=float(wins / losses) if losses else None,
        max_drawdown_pct=float(max_drawdown),
        trades=[
            {k: float(v) if isinstance(v, Decimal) else v for k, v in t.items()}
            for t in trades
        ],
        equity_curve=[
            {"date": r["date"], "equity_usd": float(r["equity_usd"])} for r in curve
        ],
    )
