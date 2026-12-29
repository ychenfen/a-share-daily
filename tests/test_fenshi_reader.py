import csv
import gzip
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import fenshi_reader  # noqa: E402

HEADER = "code,time,open,price,high,low,vol,amount,avg_price"
OLD = [
    "600519,09:31,1500.00,1500.00,1500.00,1500.00,200,30000000.00,1500.000",
    "688981,09:30,110.00,110.00,110.00,110.00,12850,1413500.00,1.100",
    "688981,09:31,110.10,110.10,110.10,110.10,20000,2202000.00,1.101",
    "SH000001,09:31,3600.00,3600.00,3600.00,3600.00,5000000,6000000000.00,12.000",
]


class FenshiReaderTests(unittest.TestCase):
    def test_only_the_stock_recorded_in_shares_is_converted_and_twice_is_the_same(self):
        with tempfile.TemporaryDirectory() as folder:
            old, new, again = (Path(folder) / name for name in ("old.gz", "new.gz", "again.gz"))
            old.write_bytes(gzip.compress(("\n".join([HEADER, *OLD]) + "\n").encode()))
            fenshi_reader.main([str(old), str(new)])
            fenshi_reader.main([str(new), str(again)])
            with gzip.open(new, "rt", encoding="utf-8", newline="") as stream:
                rows = list(csv.DictReader(stream))
            self.assertEqual([row["vol"] for row in rows], ["200", "128.5", "200", "5000000"])
            self.assertEqual([row["avg_price"] for row in rows], ["1500.000", "110.000", "110.061", "12.000"])
            self.assertEqual(gzip.decompress(new.read_bytes()), gzip.decompress(again.read_bytes()))


if __name__ == "__main__":
    unittest.main()
