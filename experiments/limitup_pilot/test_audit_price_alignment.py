import gzip
from pathlib import Path
import tempfile
import unittest

from audit_price_alignment import dated_files, price_status, read_rows


class PriceAlignmentChecks(unittest.TestCase):
    def test_exact_price_definitions(self):
        self.assertEqual(price_status("10.00", "10.0", "10"), "U")
        self.assertEqual(price_status("10", "9.99", "10"), "Z")
        self.assertEqual(price_status("9.99", "9.99", "10"), "below_limit")

    def test_special_and_invalid_prices_are_not_assumed_boards(self):
        self.assertEqual(price_status("12", "11", "10"), "above_limit")
        self.assertEqual(price_status("10", "10.01", "10"), "invalid")
        self.assertEqual(price_status("NaN", "10", "10"), "invalid")

    def test_reserved_year_rejected_before_opening(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            (p / "20260102.csv.gz").write_text("must not be opened")
            self.assertEqual(dated_files(p, 2023), [])
            with self.assertRaises(ValueError):
                dated_files(p, 2026)
            with self.assertRaises(ValueError):
                read_rows(p / "20260102.csv.gz", 2026, {})

    def test_mislabeled_file_date_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "20230103.csv.gz"
            with gzip.open(p, "wt") as f:
                f.write("trade_date,ts_code\n20230104,600000.SH\n")
            with self.assertRaises(ValueError):
                read_rows(p, 2023, {})


if __name__ == "__main__":
    unittest.main()
