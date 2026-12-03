"""Frozen chronological strategy comparison; validation never reselects a winner."""

import hashlib
import json
import statistics
from decimal import Decimal

from .backtest import read_bars, replay
from .strategy import VARIANTS, decide, indicators

SPLIT = "2024-07-01"


def choose(training, validation, stress):
    """Select once on training profit, then apply all predeclared promotion gates."""
    winner = max(
        VARIANTS,
        key=lambda name: (training[name]["net_pnl_usd"], -VARIANTS.index(name)),
    )
    baseline = "baseline"
    if winner == baseline:
        return dict(
            selected_on_training=winner,
            active_variant=baseline,
            checks={},
            reason="Baseline has the best training profit, with simpler rules winning ties",
        )

    def delta(scores):
        return Decimal(str(scores[winner]["net_pnl_usd"])) - Decimal(
            str(scores[baseline]["net_pnl_usd"])
        )

    checks = dict(
        training_trade_count=training[winner]["trade_count"] >= 3,
        validation_trade_count=validation[winner]["trade_count"] >= 3,
        training_net_improves=delta(training) > Decimal("0.01"),
        validation_net_improves=delta(validation) > Decimal("0.01"),
        training_drawdown_not_worse=training[winner]["max_drawdown_pct"]
        <= training[baseline]["max_drawdown_pct"],
        validation_drawdown_not_worse=validation[winner]["max_drawdown_pct"]
        <= validation[baseline]["max_drawdown_pct"],
        validation_beats_matched_spy=validation[winner]["excess_vs_spy_usd"] > 0,
        stress_improvement_nonnegative=delta(stress) >= 0,
    )
    passed = all(checks.values())
    return dict(
        selected_on_training=winner,
        active_variant=winner if passed else baseline,
        checks=checks,
        reason="All promotion checks passed"
        if passed
        else "Challenger failed predeclared promotion checks; retain baseline",
    )


def build(root):
    """Load every frozen capture and archive, verifying its identity before scoring."""
    directory = root / "fixtures/experiments"
    evidence = root / "evidence/experiments/quant-v1"
    news_path, index_path = directory / "news.json", evidence / "interpretations.json"
    news = json.loads(news_path.read_text())
    index = json.loads(index_path.read_text())
    if hashlib.sha256(news_path.read_bytes()).hexdigest() != index["news_sha256"]:
        raise ValueError("News changed after inference capture")
    captures = {r["event_id"]: r for r in index["results"]}
    if len(captures) != len(index["results"]) or set(captures) != {
        n["id"] for n in news
    }:
        raise ValueError("Incomplete or duplicate inference set")
    paths = [
        news_path,
        index_path,
        root / "docs/quant-experiment-plan.md",
        root / "desk/strategy.py",
        root / "desk/experiments.py",
        root / "desk/backtest.py",
        root / "scripts/report_experiments.py",
        root / "scripts/capture_quant_interpretations.py",
        root / "scripts/fetch_profitability_prices.py",
    ]
    prices, sources = {}, {}
    for ticker in ("NVDA", "MSFT", "AMD", "SPY"):
        path = directory / f"{ticker.lower()}-yahoo.json"
        archive = json.loads(path.read_text())
        prices[ticker] = read_bars(archive, ticker)
        sources[ticker] = {k: archive[k] for k in ("source_url", "retrieved_at")}
        paths.append(path)
    calendar = [r["date"] for r in prices["SPY"]]
    decisions = {name: [] for name in VARIANTS}
    features, costs, latencies, fingerprints = [], [], [], set()
    actual_orders = 0
    for n in news:
        record = captures[n["id"]]
        path = root / record["capture"]
        if hashlib.sha256(path.read_bytes()).hexdigest() != record["capture_sha256"]:
            raise ValueError("Inference capture hash mismatch")
        capture = json.loads(path.read_text())
        receipt = capture["receipt"]
        if (
            capture["news"] != n
            or receipt != record["receipt"]
            or receipt["event_id"] != n["id"]
        ):
            raise ValueError("Inference receipt/input mismatch")
        if len(capture["traces"]) != 1 or capture["exit_code"] != 0:
            raise ValueError("Each experiment event needs one successful trace")
        trace = capture["traces"][0]
        fingerprints.add(trace["fingerprint"])
        costs.append(trace["reported_usd"])
        latencies.append(capture["client_wall_s"])
        actual_orders += receipt["outcome"] == "simulated_order_accepted"
        paths.append(path)
        f = indicators(
            prices[n["ticker"]], n["publication_date"], session_dates=calendar
        )
        features.append(
            dict(
                event_id=n["id"],
                ticker=n["ticker"],
                publication_date=n["publication_date"],
                interpretation=receipt["interpretation"],
                event_type=receipt["event_type"],
                capture=record["capture"],
                features=f,
            )
        )
        supporting = receipt.get("evidence", "")
        supported = (
            receipt["ticker"] == n["ticker"]
            and len(supporting) >= 12
            and supporting in n["body"]
        )
        for variant in VARIANTS:
            decision = decide(
                receipt["interpretation"],
                receipt["event_type"],
                f,
                variant,
                supported=supported,
            )
            decisions[variant].append(
                dict(
                    event_id=n["id"],
                    ticker=n["ticker"],
                    publication_date=n["publication_date"],
                    split="training" if n["publication_date"] < SPLIT else "validation",
                    **decision,
                )
            )
    if len(fingerprints) != 1 or None in fingerprints:
        raise ValueError("Interpretations must use one verified program fingerprint")
    if actual_orders:
        raise ValueError(
            "Research capture unexpectedly created orders; inspect before scoring"
        )

    def score(events, horizon=5, bps=10):
        result = replay(
            events, prices, horizon=horizon, slippage_bps=bps, session_dates=calendar
        )
        benchmark = replay(
            [dict(e, ticker="SPY") for e in events],
            prices,
            horizon=horizon,
            slippage_bps=bps,
            session_dates=calendar,
        )
        return dict(
            result,
            matched_spy_net_usd=benchmark["net_pnl_usd"],
            excess_vs_spy_usd=result["net_pnl_usd"] - benchmark["net_pnl_usd"],
        )

    splits, sensitivity = {}, {}
    for split in ("training", "validation"):
        splits[split], sensitivity[split] = {}, {}
        for variant in VARIANTS:
            selected = [
                d
                for d in decisions[variant]
                if d["split"] == split and d["action"] == "buy"
            ]
            splits[split][variant] = score(selected)
            sensitivity[split][variant] = {
                "one_session": score(selected, 1),
                "twenty_sessions": score(selected, 20),
                "stress_cost": score(selected, bps=25),
            }
    chosen = choose(
        splits["training"],
        splits["validation"],
        {v: sensitivity["validation"][v]["stress_cost"] for v in VARIANTS},
    )
    baselines = {
        split: score(
            [
                dict(
                    event_id=n["id"],
                    ticker=n["ticker"],
                    publication_date=n["publication_date"],
                )
                for n in news
                if (n["publication_date"] < SPLIT) == (split == "training")
            ]
        )
        for split in splits
    }
    cost = sum(costs) if all(c is not None for c in costs) else None
    return dict(
        experiment_id="quant-v1",
        protocol_commit="a34292188cdfc7402a28b632f74344d6b082758f",
        protocol="docs/quant-experiment-plan.md",
        split_date=SPLIT,
        event_count=len(news),
        features=features,
        decisions=decisions,
        scores=splits,
        sensitivity=sensitivity,
        buy_every_event=baselines,
        choice=chosen,
        inference=dict(
            calls=len(costs),
            reported_usd=cost,
            client_wall_median_s=statistics.median(latencies),
            client_wall_p95_s=sorted(latencies)[-1],
            p95_note="Descriptive and unstable: n=16",
            program_fingerprints=sorted(fingerprints),
        ),
        actual_receipt_orders=actual_orders,
        actual_trading_pnl_usd=0,
        sources=sources,
        input_sha256={
            str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(paths)
        },
        limitations=[
            "Retrospective chronological validation, not unseen by the pretrained model",
            "12 consistent earnings summaries plus four purposive event examples",
            "Paraphrased narrow facts, not full-article sentiment accuracy",
            "Conditional execution; actual source/time/quote gates were not satisfied",
            "No dividends, taxes, data/infrastructure costs or live fills",
        ],
    )
