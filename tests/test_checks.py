import os
import tempfile
import unittest
from datetime import date

import database
from checks import check_invoice, is_duplicate, verdict


class DuplicateCheckTests(unittest.TestCase):
    def test_matching_seen_invoice_has_duplicate_verdict(self):
        invoice = {
            "vendor": " Acme Ltd ",
            "invoice_number": " INV-42 ",
            "invoice_date": date.today().isoformat(),
            "total": 10,
            "line_items": [{"amount": 10}],
            "tax": 0,
        }

        problems = check_invoice(invoice, {("acme ltd", "inv-42")})

        self.assertTrue(is_duplicate(problems))
        self.assertEqual(verdict(problems), "DUPLICATE")

    def test_approved_invoice_is_detected_on_the_next_check(self):
        invoice = {
            "vendor": "Acme Ltd",
            "invoice_number": "INV-42",
            "invoice_date": date.today().isoformat(),
            "total": 10,
        }
        original_db_file = database.DB_FILE

        with tempfile.TemporaryDirectory() as temp_dir:
            database.DB_FILE = os.path.join(temp_dir, "invoices.db")
            try:
                self.assertTrue(database.record(invoice))
                problems = check_invoice(invoice, database.get_seen())
            finally:
                database.DB_FILE = original_db_file

        self.assertTrue(is_duplicate(problems))
        self.assertEqual(verdict(problems), "DUPLICATE")

    def test_duplicate_takes_priority_over_other_problems(self):
        problems = [
            "Possible DUPLICATE: this vendor and invoice number were seen before",
            "No line items found",
        ]

        self.assertEqual(verdict(problems), "DUPLICATE")

    def test_unseen_invoice_is_not_a_duplicate(self):
        self.assertFalse(is_duplicate(["Missing required field: invoice_date"]))
        self.assertEqual(verdict(["Missing required field: invoice_date"]), "NEEDS A HUMAN LOOK")


if __name__ == "__main__":
    unittest.main()
