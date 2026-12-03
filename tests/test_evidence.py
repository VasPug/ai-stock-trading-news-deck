import unittest

from desk.evidence import redact, summarize_trace


class EvidenceTests(unittest.TestCase):
    def test_preserves_reported_usage_without_inventing_cost(self):
        r = summarize_trace(
            {
                "fingerprint": "abc",
                "engine_build": "beta",
                "took_ms": {"total": 35},
                "usage": {"total": {"input_tokens": 10}},
                "model_calls": [{"model": "reader", "ms": 12}],
            }
        )
        self.assertEqual(r["runtime_ms"], 35)
        self.assertIsNone(r["reported_usd"])
        self.assertEqual(r["usage"]["total"]["input_tokens"], 10)

    def test_redacts_nested_credentials_not_metrics(self):
        r = redact(
            {
                "Authorization": "Bearer secret",
                "nested": {"api_key": "secret", "input_tokens": 14},
                "text": "https://x.test/?token=abc&x=1",
            }
        )
        self.assertNotIn("secret", str(r))
        self.assertNotIn("token=abc", str(r))
        self.assertEqual(r["nested"]["input_tokens"], 14)


class ActualTraceShapeTests(unittest.TestCase):
    def test_nested_program_metadata_keeps_turn_metrics(self):
        from desk.evidence import extract_traces

        traces = extract_traces(
            {
                "data": {
                    "message": {
                        "cost": 0,
                        "trace_info": {
                            "program": {"fingerprint": "abc", "engine_build": "beta"},
                            "took_ms": {"total": 2045.3},
                            "usage": {"total": {"tokens_in": 265}},
                        },
                    }
                }
            }
        )
        self.assertEqual(len(traces), 1)
        self.assertEqual(traces[0]["runtime_ms"], 2045.3)
        self.assertEqual(traces[0]["fingerprint"], "abc")


class CostTests(unittest.TestCase):
    def test_uses_runtime_reconciled_cost(self):
        r = summarize_trace(
            {"usage": {"metered": {"cost_usd": 0.000994982, "billed_usd": 0.00061273}}}
        )
        self.assertEqual(r["reported_usd"], 0.000994982)
