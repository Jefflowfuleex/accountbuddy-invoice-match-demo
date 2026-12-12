"""Run with python -B -m unittest -v in the demo directory."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import match


class QuantityTests(unittest.TestCase):
    def setUp(self):
        self.case = {
            "purchase_order": {"id": "X1", "item": "KIT", "units": 10},
            "invoice": {"id": "X2", "item": "KIT", "po": "X1", "units": 10},
            "delivery_order": {"id": "X3", "item": "KIT", "po": "X1", "units": 10},
        }

    def test_sample_and_evidence(self):
        reports = match.read_cases(match.SAMPLE)
        self.assertEqual([r["status"] for r in reports],
                         ["MATCH", "QUANTITY_MISMATCH", "MISSING_DELIVERY_ORDER"])
        original = json.loads(match.SAMPLE.read_text(encoding="utf-8"))
        self.assertEqual([r["evidence"] for r in reports], original)
        self.assertEqual([r["invoice_minus_received"] for r in reports], [0, 20, None])
        self.assertEqual([r["invoice_minus_ordered"] for r in reports], [0, 0, 0])
        self.assertEqual(reports[1]["evidence"]["invoice"]["units"], 100)
        self.assertEqual(reports[1]["evidence"]["delivery_order"]["units"], 80)

    def test_order_only_difference(self):
        self.case["purchase_order"]["units"] = 12
        result = match.compare(self.case)
        self.assertEqual(result["status"], "QUANTITY_MISMATCH")
        self.assertEqual(result["invoice_minus_ordered"], -2)
        self.assertEqual(result["invoice_minus_received"], 0)

    def test_over_delivery(self):
        self.case["delivery_order"]["units"] = 17
        self.assertEqual(match.compare(self.case)["invoice_minus_received"], -7)

    def test_zero_is_evidence(self):
        self.case["delivery_order"]["units"] = 0
        result = match.compare(self.case)
        self.assertEqual(result["status"], "QUANTITY_MISMATCH")
        self.assertEqual(result["invoice_minus_received"], 10)

    def test_missing_receipt_preserves_order_difference(self):
        del self.case["delivery_order"]
        self.case["invoice"]["units"] = 11
        result = match.compare(self.case)
        self.assertEqual(result["status"], "MISSING_DELIVERY_ORDER")
        self.assertEqual(result["invoice_minus_ordered"], 1)
        self.assertIsNone(result["invoice_minus_received"])
        self.assertIsNone(result["evidence"]["delivery_order"])

    def test_invalid_quantities(self):
        for units in (True, False, -1, "10", 10.0, None, 1_000_000_000, 0):
            with self.subTest(units=units), self.assertRaises(ValueError):
                self.case["invoice"]["units"] = units
                match.compare(self.case)

    def test_wrong_item_or_reference(self):
        for role in ("delivery_order", "invoice"):
            for key in ("po", "item"):
                with self.subTest(role=role, key=key), self.assertRaises(ValueError):
                    match.compare({**self.case, role: {**self.case[role], key: "OTHER"}})

    def test_unexpected_or_missing_fields(self):
        for key in ("invoice", "purchase_order"):
            with self.assertRaises(ValueError):
                match.compare({k: v for k, v in self.case.items() if k != key})
        for bad in ({"extra": 0}, {"id": "bad\nid"}, {"item": ""}):
            with self.assertRaises(ValueError):
                match.compare({**self.case, "invoice": {**self.case["invoice"], **bad}})

    def test_cli_offline_sample_from_another_directory(self):
        with tempfile.TemporaryDirectory() as folder:
            entry = str(Path(match.__file__).resolve())
            for option in ([], ["--json"]):
                run = subprocess.run([sys.executable, "-I", "-S", "-B", entry, *option],
                                     cwd=folder, capture_output=True, text=True, check=True)
                self.assertEqual(run.stderr, "")
                if option:
                    self.assertEqual(json.loads(run.stdout), match.read_cases(match.SAMPLE))
                else:
                    for phrase in ("[PO-B]", "[INV-B]", "[DO-B]", "+20", "unknown"):
                        self.assertIn(phrase, run.stdout)
            self.assertEqual(list(Path(folder).iterdir()), [])

    def test_cli_rejects_invalid_batches_without_partial_output(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "invalid.json"
            for text in ("[", "[]", "{}", '[{"id":1,"id":2}]',
                         json.dumps([self.case, self.case]), json.dumps([self.case, {}])):
                with self.subTest(text=text):
                    path.write_text(text, encoding="utf-8")
                    run = subprocess.run([sys.executable, "-I", "-S", "-B", match.__file__, path],
                                         cwd=folder, capture_output=True, text=True)
                    self.assertEqual(run.returncode, 2)
                    self.assertIn("Input error", run.stderr)
                    self.assertEqual(run.stdout, "")


if __name__ == "__main__":
    unittest.main()
