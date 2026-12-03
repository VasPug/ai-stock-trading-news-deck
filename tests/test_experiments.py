import copy
import json
import tempfile
import unittest
from pathlib import Path

from desk import experiments


def score(profit=10, trades=4, drawdown=0.2, excess=1):
    return dict(
        net_pnl_usd=profit,
        trade_count=trades,
        max_drawdown_pct=drawdown,
        excess_vs_spy_usd=excess,
    )


class SelectionTests(unittest.TestCase):
    def test_archived_experiment_keeps_complete_cohort_and_actual_receipts_separate(
        self,
    ):
        report = experiments.build(Path(__file__).resolve().parents[1])
        self.assertEqual(report["event_count"], 16)
        self.assertEqual(report["actual_receipt_orders"], 0)
        self.assertEqual(report["inference"]["calls"], 16)
        self.assertEqual({len(rows) for rows in report["decisions"].values()}, {16})
        for row in report["features"]:
            self.assertLess(row["features"]["as_of"], row["publication_date"])
        for split, scores in report["scores"].items():
            for variant, result in scores.items():
                selected = {
                    r["event_id"]
                    for r in report["decisions"][variant]
                    if r["action"] == "buy" and r["split"] == split
                }
                self.assertEqual({t["event_id"] for t in result["trades"]}, selected)

    def test_changing_news_after_inference_invalidates_comparison(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            news = target / "fixtures/experiments/news.json"
            index = target / "evidence/experiments/quant-v1/interpretations.json"
            news.parent.mkdir(parents=True)
            index.parent.mkdir(parents=True)
            rows = json.loads((root / "fixtures/experiments/news.json").read_text())
            rows[0]["body"] = "Changed sentiment after seeing returns"
            news.write_text(json.dumps(rows))
            index.write_bytes(
                (
                    root / "evidence/experiments/quant-v1/interpretations.json"
                ).read_bytes()
            )
            with self.assertRaisesRegex(ValueError, "News changed"):
                experiments.build(target)

    def test_training_tie_keeps_simpler_baseline(self):
        scores = {name: score() for name in experiments.VARIANTS}
        result = experiments.choose(scores, scores, scores)
        self.assertEqual(result["selected_on_training"], "baseline")
        self.assertEqual(result["active_variant"], "baseline")

    def test_validation_cannot_choose_a_different_challenger(self):
        training = {name: score() for name in experiments.VARIANTS}
        training["rsi_guard"] = score(20)
        validation = copy.deepcopy(training)
        validation["rsi_guard"] = score(-5)
        validation["band_guard"] = score(100)
        result = experiments.choose(training, validation, validation)
        self.assertEqual(result["selected_on_training"], "rsi_guard")
        self.assertEqual(result["active_variant"], "baseline")
        self.assertFalse(result["checks"]["validation_net_improves"])

    def test_better_return_with_worse_drawdown_or_sparse_trades_cannot_promote(self):
        training = {name: score() for name in experiments.VARIANTS}
        training["rsi_guard"] = score(20)
        for bad in (score(20, trades=2), score(20, drawdown=0.3), score(20, excess=-1)):
            validation = dict(training, rsi_guard=bad)
            self.assertEqual(
                experiments.choose(training, validation, training)["active_variant"],
                "baseline",
            )
        stress = dict(training, rsi_guard=score(9))
        self.assertEqual(
            experiments.choose(training, training, stress)["active_variant"], "baseline"
        )

    def test_challenger_promotes_only_when_all_frozen_gates_pass(self):
        training = {name: score() for name in experiments.VARIANTS}
        training["event_confirmation"] = score(12, drawdown=0.1)
        result = experiments.choose(training, training, training)
        self.assertEqual(result["active_variant"], "event_confirmation")
        self.assertTrue(all(result["checks"].values()))

    def test_boundary_improvement_is_not_rounded_into_promotion(self):
        training = {name: score() for name in experiments.VARIANTS}
        training["band_guard"] = score(10.01)
        result = experiments.choose(training, training, training)
        self.assertEqual(result["active_variant"], "baseline")
