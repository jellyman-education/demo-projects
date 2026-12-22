import tempfile
import unittest
from pathlib import Path

from scripts.check_dataset_privacy import scan_file


class DatasetPrivacyTests(unittest.TestCase):
    def scan(self, name, body):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / name
            path.write_text(body, encoding="utf-8")
            return scan_file(path)

    def test_aggregate_csv_passes(self):
        self.assertEqual(self.scan("summary.csv", "month,orders,revenue\nJan,120,1599\n"), set())

    def test_populated_sensitive_column_flags(self):
        self.assertIn("populated potentially sensitive field", self.scan("test.csv", "customer_id,total\nDEMO-001,20\n"))

    def test_empty_sensitive_column_passes(self):
        self.assertEqual(self.scan("test.csv", "email,total\n,20\n"), set())

    def test_nested_email_flags(self):
        self.assertIn("email-like value", self.scan("nested.json", '{"items":[{"note":"demo@example.invalid"}]}'))

    def test_card_like_value_flags(self):
        self.assertIn("payment-card-like value", self.scan("test.tsv", "note\n4111111111111111\n"))

    def test_bad_json_requires_review(self):
        self.assertTrue(self.scan("bad.json", "{"))

    def test_archive_requires_review(self):
        self.assertTrue(self.scan("unknown.zip", "not actually an archive"))


if __name__ == "__main__":
    unittest.main()
