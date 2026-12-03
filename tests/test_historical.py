import unittest

from desk.historical import completed_closes, load_cases


class HistoricalTests(unittest.TestCase):
    def test_cutoff_excludes_same_day_and_future(self):
        result = {
            "timestamp": [1714564800, 1714651200],
            "indicators": {"quote": [{"close": [10, 9000]}]},
        }
        rows = completed_closes(result, "2024-05-02")
        self.assertEqual(rows, [{"date": "2024-05-01", "close": "10"}])

    def test_real_cases_have_provenance_and_no_invented_quote(self):
        cases = load_cases()
        self.assertEqual(len(cases), 3)
        for case in cases:
            self.assertEqual(len(case["closes"]), 20)
            self.assertTrue(
                all(r["date"] < case["publication_date"] for r in case["closes"])
            )
            self.assertIsNone(case["published_at"])
            self.assertIsNone(case["quote"]["price"])
            self.assertTrue(case["url"].startswith("https://"))
            self.assertEqual(case["news_mode"], "historical_excerpt")
