import csv
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

import coverage  # noqa: E402
import record_archive  # noqa: E402
import snapshot  # noqa: E402
import validate  # noqa: E402

DAY = "2026-12-16"


class DataGateTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.data = Path(folder.name)
        for target, name, value in (
            (snapshot, "DATA_DIR", self.data),
            (record_archive, "ARCHIVE_DIR", self.data / "archive"),
        ):
            patcher = patch.object(target, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        self.daily = {DAY: {"date": DAY, "上证指数_close": "3619.41", "limit_up": "2",
                            "broken": "0", "limit_down": "0", "broken_rate": "0.0",
                            "max_streak": "2", "streak_2plus": "1"}}

    def write(self, name, header, *rows):
        path = self.data / name
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=header, restval="")
            writer.writeheader()
            writer.writerows(rows)

    def pulse(self, at, close, source, day=DAY):
        return {"captured_at": at, "date": day, "上证指数_close": close, "source": source}

    def test_intraday_values_labelled_as_a_close_are_reported(self):
        self.write("pulses/2026-12.csv", snapshot.PULSE_HEADER,
                   self.pulse(f"{DAY} 10:02", "3612.00", "live"),
                   self.pulse(f"{DAY} 13:59", "3608.88", "final"),
                   self.pulse(f"{DAY} 18:20", "3608.88", "final"),
                   self.pulse(f"{DAY} 21:22", "3619.41", "final"))
        found = validate.pulse_warnings(self.daily)
        self.assertEqual(len(found), 2)
        self.assertIn("还没到 2026-12-16 15:00", found[0])
        self.assertIn("3608.88 不是 2026-12-16 的收盘 3619.41", found[1])

    def test_closing_values_labelled_as_live_are_reported(self):
        self.write("pulses/2026-12.csv", snapshot.PULSE_HEADER,
                   self.pulse(f"{DAY} 18:20", "3619.41", "live"),
                   self.pulse("2026-12-17 09:12", "3619.41", "live"),
                   self.pulse("2026-12-17 01:40", "3619.41", "final"))
        self.assertEqual(len(validate.pulse_warnings(self.daily)), 2)

    def test_lists_with_repeats_or_other_counts_are_reported(self):
        def lists(*rows):
            self.write(f"archive/pools/{DAY}_zt.csv", record_archive.ZT_HEADER, *rows)
            self.write(f"archive/pools/{DAY}_zb.csv", record_archive.ZB_HEADER)
            self.write(f"archive/pools/{DAY}_dt.csv", record_archive.DT_HEADER)

        lists({"code": "600001", "lbc": "2"}, {"code": "600002", "lbc": "1"})
        self.assertEqual(validate.pool_warnings(self.daily), [])
        lists({"code": "600001", "lbc": "2"}, {"code": "600001", "lbc": "2"},
              {"code": "600002", "lbc": "1"})
        found = validate.pool_warnings(self.daily)
        self.assertIn("1 行重复", found[0])
        self.assertIn("limit_up 日表 2 名单 3", found[1])

    def test_a_broken_completeness_table_blocks_the_commit(self):
        self.assertIn("缺少", validate.coverage_errors()[0])
        self.write("coverage.csv", coverage.COVERAGE_HEADER, {"date": DAY})
        self.assertEqual(validate.coverage_errors(), [])
        self.write("coverage.csv", coverage.COVERAGE_HEADER, {"date": DAY}, {"date": DAY})
        self.assertIn("唯一", validate.coverage_errors()[0])
        self.write("coverage.csv", ["date", "daily_at"], {"date": DAY})
        self.assertIn("表头", validate.coverage_errors()[0])


if __name__ == "__main__":
    unittest.main()
