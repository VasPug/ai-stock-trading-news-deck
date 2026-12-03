"""Predeclared research signals; an indicator never overrides order safety checks."""

from datetime import date
from decimal import Decimal

from .backtest import _number

VARIANTS = ("baseline", "rsi_guard", "band_guard", "event_confirmation")


def indicators(rows, cutoff, session_dates=None):
    """Wilder RSI14 and population Bollinger(20,2), on 100 prior closes only."""
    date.fromisoformat(cutoff)
    prior = []
    for row in rows:
        date.fromisoformat(row["date"])
        if row["date"] < cutoff:
            prior.append(row)
    dates = [r["date"] for r in prior]
    if dates != sorted(set(dates)) or len(prior) < 100:
        raise ValueError("Need 100 unique chronological pre-event closes")
    prior = prior[-100:]
    if session_dates is not None:
        expected = [d for d in session_dates if d < cutoff][-100:]
        if [r["date"] for r in prior] != expected or len(expected) != 100:
            raise ValueError("Missing required indicator session")
    values = [_number(r["close"], positive=True) for r in prior]
    changes = [b - a for a, b in zip(values, values[1:])]
    gains = [max(Decimal(0), change) for change in changes]
    losses = [max(Decimal(0), -change) for change in changes]
    gain, loss = sum(gains[:14]) / 14, sum(losses[:14]) / 14
    for up, down in zip(gains[14:], losses[14:]):
        gain, loss = (gain * 13 + up) / 14, (loss * 13 + down) / 14
    rsi = (
        Decimal(50)
        if gain == loss == 0
        else Decimal(100)
        if loss == 0
        else 100 - 100 / (1 + gain / loss)
    )
    sma20, sma5 = sum(values[-20:]) / 20, sum(values[-5:]) / 5
    deviation = (sum((v - sma20) ** 2 for v in values[-20:]) / 20).sqrt()
    z = (values[-1] - sma20) / deviation if deviation else Decimal(0)
    return dict(
        sma5=float(sma5),
        sma20=float(sma20),
        rsi14=float(rsi),
        bb_z20=float(z),
        bb_lower=float(sma20 - 2 * deviation),
        bb_upper=float(sma20 + 2 * deviation),
        history_count=100,
        as_of=prior[-1]["date"],
    )


def decide(sentiment, event_type, features, variant, supported=True, safety_ok=True):
    """Return a research action/reason; buy means eligible subject to live gates."""
    if variant not in VARIANTS:
        raise ValueError("Unknown strategy variant")
    if not safety_ok:
        return dict(action="blocked", reason="Mandatory safety gate failed")
    if sentiment in ("unfavorable", "irrelevant"):
        return dict(
            action="no_trade", reason="Business interpretation is not favorable"
        )
    if sentiment != "favorable" or not supported:
        return dict(
            action="review", reason="Uncertain or unsupported business evidence"
        )
    if features is None:
        return dict(
            action="blocked", reason="Required indicator history is unavailable"
        )
    f = {k: _number(features[k]) for k in ("sma5", "sma20", "rsi14", "bb_z20")}
    if not 0 <= f["rsi14"] <= 100 or min(f["sma5"], f["sma20"]) <= 0:
        raise ValueError("Invalid indicator values")
    if variant == "event_confirmation" and event_type not in (
        "earnings",
        "product",
        "acquisition",
    ):
        return dict(action="review", reason="This event type requires review")
    if f["sma5"] <= f["sma20"]:
        return dict(action="no_trade", reason="SMA5 does not exceed SMA20")
    rsi_ok = 50 <= f["rsi14"] <= 70
    band_ok = 0 <= f["bb_z20"] <= 2
    admitted = (
        variant == "baseline"
        or variant == "rsi_guard"
        and rsi_ok
        or variant == "band_guard"
        and band_ok
        or variant == "event_confirmation"
        and (
            (event_type == "earnings" and f["rsi14"] >= 50 and f["bb_z20"] <= 2)
            or (event_type in ("product", "acquisition") and rsi_ok and band_ok)
        )
    )
    return dict(
        action="buy" if admitted else "no_trade",
        reason="Favorable event and quantitative confirmation"
        if admitted
        else "Event/indicator confirmation failed",
    )
