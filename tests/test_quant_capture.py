import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from desk.ledger import Desk
from scripts import capture_quant_interpretations as capture


class QuantCaptureTests(unittest.TestCase):
    def test_timeout_is_saved_and_never_silently_retried_even_after_receipt(self):
        original = Path(__file__).resolve().parents[1]
        news = json.loads((original / "fixtures/experiments/news.json").read_text())[0]
        for committed in (False, True):
            with (
                self.subTest(committed=committed),
                tempfile.TemporaryDirectory() as tmp,
            ):
                root = Path(tmp)
                fixtures = root / "fixtures/experiments"
                fixtures.mkdir(parents=True)
                (root / ".runtime").mkdir()
                (fixtures / "news.json").write_text(json.dumps([news]))
                shutil.copyfile(
                    original
                    / f"fixtures/experiments/{news['ticker'].lower()}-yahoo.json",
                    fixtures / f"{news['ticker'].lower()}-yahoo.json",
                )
                folder = root / "evidence/experiments/quant-v1/inference"

                def timeout(*args, **kwargs):
                    if committed:
                        Desk(root / ".runtime/desk.sqlite").record(
                            dict(
                                event_id=news["id"],
                                ticker=news["ticker"],
                                program_version="1.0.0",
                                sentiment="favorable",
                                evidence=news["body"],
                                reason="Saved before timeout",
                                outcome="no_trade",
                            )
                        )
                    raise subprocess.TimeoutExpired(
                        "apollo", 120, output=b"partial output", stderr=b"timed out"
                    )

                with (
                    patch.object(capture, "ROOT", root),
                    patch.object(capture, "FOLDER", folder),
                ):
                    with patch.object(capture.subprocess, "run", side_effect=timeout):
                        with self.assertRaises(RuntimeError):
                            capture.main()
                    saved = json.loads((folder / (news["id"] + ".json")).read_text())
                    self.assertEqual(saved["exit_code"], 124)
                    self.assertEqual(saved["response"]["error"]["code"], "CLI_TIMEOUT")
                    self.assertIn("partial output", saved["response"]["partial_stdout"])
                    self.assertEqual(bool(saved["receipt"]), committed)
                    self.assertLessEqual(saved["started_at"], saved["completed_at"])
                    with patch.object(
                        capture.subprocess,
                        "run",
                        side_effect=AssertionError("Unexpected repeat inference"),
                    ):
                        with self.assertRaisesRegex(
                            RuntimeError, "requires inspection"
                        ):
                            capture.main()
