import unittest
import csv
import tempfile
from pathlib import Path

from invoice_tool import process_invoices


class TestInvoiceTool(unittest.TestCase):

    def create_csv(self, folder, name, rows):
        path = Path(folder) / name

        with path.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(
                file,
                fieldnames=[
                    "invoice_id", "date", "customer_code",
                    "quantity", "unit_price", "tax_rate"
                ]
            )
            writer.writeheader()
            writer.writerows(rows)

        return path

    def test_normal_records(self):
        with tempfile.TemporaryDirectory() as folder:
            source = self.create_csv(folder, "normal.csv", [
                {
                    "invoice_id": "INV001",
                    "date": "2026-12-01",
                    "customer_code": "C001",
                    "quantity": "2",
                    "unit_price": "100",
                    "tax_rate": "18"
                }
            ])

            output = Path(folder) / "output.csv"
            process_invoices(source, output)

            with output.open(newline="") as file:
                self.assertEqual(len(list(csv.DictReader(file))), 1)

    def test_empty_file(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "empty.csv"
            source.write_text("", encoding="utf-8")

            output = Path(folder) / "output.csv"

            with self.assertRaises(ValueError):
                process_invoices(source, output)

    def test_duplicate_records(self):
        with tempfile.TemporaryDirectory() as folder:
            record = {
                "invoice_id": "INV001",
                "date": "2026-12-01",
                "customer_code": "C001",
                "quantity": "2",
                "unit_price": "100",
                "tax_rate": "18"
            }

            source = self.create_csv(
                folder, "duplicate.csv", [record, record]
            )

            output = Path(folder) / "output.csv"
            process_invoices(source, output)

            with output.open(newline="") as file:
                self.assertEqual(len(list(csv.DictReader(file))), 1)


if __name__ == "__main__":
    unittest.main()