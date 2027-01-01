import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.daily_recruitment_audit import benchmark_classifier, run_audit


class TestDailyRecruitmentAudit(unittest.TestCase):

    def test_benchmark_classifier(self):
        results = benchmark_classifier()
        self.assertIn("postings_evaluated", results)
        self.assertGreater(results["postings_evaluated"], 2000)
        self.assertIn("flagged_ghost_listings", results)
        self.assertIn("snorkel_kappa", results)
        self.assertAlmostEqual(results["snorkel_kappa"], 0.589, places=3)
        self.assertIn("roc_auc_score", results)
        self.assertAlmostEqual(results["roc_auc_score"], 0.932, places=3)
        self.assertIn("inference_latency_ms", results)
        self.assertIsInstance(results["inference_latency_ms"], float)

    @patch("scripts.daily_recruitment_audit.LEDGER_FILE")
    @patch("scripts.daily_recruitment_audit.AUDIT_MD")
    def test_run_audit(self, mock_audit_md, mock_ledger_file):
        mock_ledger_file.exists.return_value = False
        mock_audit_md.exists.return_value = False

        md_store = {"text": ""}

        def md_write(content, *args, **kwargs):
            md_store["text"] = content

        def md_read(*args, **kwargs):
            return md_store["text"]

        mock_audit_md.write_text.side_effect = md_write
        mock_audit_md.read_text.side_effect = md_read

        with patch("builtins.print") as mock_print:
            run_audit()

        mock_ledger_file.write_text.assert_called_once()
        ledger_data = json.loads(mock_ledger_file.write_text.call_args[0][0])
        self.assertEqual(len(ledger_data), 1)
        self.assertEqual(ledger_data[0]["postings_evaluated"], 2851)
        self.assertAlmostEqual(ledger_data[0]["snorkel_kappa"], 0.589, places=3)

        mock_print.assert_called_once()
        self.assertIn("chore(results): daily results check", mock_print.call_args[0][0])


if __name__ == "__main__":
    unittest.main()
