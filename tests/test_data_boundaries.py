import csv
import json
import sys
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from unittest.mock import patch


SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

import backfill  # noqa: E402
import snapshot  # noqa: E402


def write_csv(path, fieldnames, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


class DataBoundaryTests(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.root = Path(self.tempdir.name)
        self.data = self.root / "data"

        daily_rows = []
        for date, close in (("2026-09-17", "3875.60"), ("2026-09-18", "3911.87")):
            row = {column: "" for column in snapshot.CSV_HEADER}
            row.update({
                "date": date,
                "上证指数_close": close,
                "上证指数_pct": "0.94",
                "amount_yi": "20771.0",
            })
            daily_rows.append(row)
        write_csv(self.data / "2026.csv", snapshot.CSV_HEADER, daily_rows)

        sectors = []
        for rank_type in ("up", "down"):
            for rank in range(1, 6):
                sectors.append({
                    "date": "2026-09-18",
                    "rank_type": rank_type,
                    "rank": rank,
                    "name": f"sector-{rank_type}-{rank}",
                    "pct": "1.00" if rank_type == "up" else "-1.00",
                    "net_inflow_yi": "1.00",
                    "leader": "示例股",
                })
        write_csv(self.data / snapshot.SECTOR_CSV, snapshot.SECTOR_HEADER, sectors)

    def tearDown(self):
        self.tempdir.cleanup()

    def test_daily_paths_exclude_sector_sidecar(self):
        with patch.object(snapshot, "DATA_DIR", self.data):
            self.assertEqual(
                [path.name for path in snapshot.daily_csv_paths()],
                ["2026.csv"],
            )

    def test_readme_uses_only_daily_rows(self):
        with (
            patch.object(snapshot, "ROOT", self.root),
            patch.object(snapshot, "DATA_DIR", self.data),
        ):
            snapshot.render_readme("2026-09-20 09:00")

        readme = (self.root / "README.md").read_text(encoding="utf-8")
        self.assertIn("共 2 个交易日", readme)
        self.assertEqual(readme.count("| 2026-09-18 |"), 1)
        self.assertIn("3911.87", readme)

    def test_track_record_is_shown_under_the_temperature(self):
        with patch.object(snapshot, "DATA_DIR", self.data):
            self.assertEqual(snapshot.radar_verdict(), [])
            (self.data / "scorecard.json").write_text('{"verdict": "猜对一半"}', encoding="utf-8")
            self.assertEqual(snapshot.radar_verdict(), [">", "> 历史成绩：猜对一半"])

    def test_backfill_does_not_replace_daily_row_with_sector_row(self):
        with (
            patch.object(snapshot, "DATA_DIR", self.data),
            patch.object(backfill, "DATA_DIR", self.data),
        ):
            rows = backfill.load_existing()

        self.assertEqual(set(rows), {"2026-09-17", "2026-09-18"})
        self.assertEqual(rows["2026-09-18"]["上证指数_close"], "3911.87")

    def full_row(self, date, close, **extra):
        row = {column: "1" for column in snapshot.CSV_HEADER}
        row.update({"date": date, "上证指数_close": close, **extra})
        return row

    def run_main(self, now, quote_dt, closes, sentiment=None):
        """用假行情跑一遍主流程，返回日表 {日期: 行}。"""
        class FixedDatetime(datetime):
            @classmethod
            def now(cls, tz=None):
                return now

        quotes = {
            code: {"close": closes, "pct": 1.0, "amount_yi": 5000.0}
            for code, _ in snapshot.INDEXES
        }
        with (
            patch.object(snapshot, "ROOT", self.root),
            patch.object(snapshot, "DATA_DIR", self.data),
            patch.object(snapshot, "datetime", FixedDatetime),
            patch.object(snapshot, "fetch_index_quotes", return_value=(quotes, quote_dt)),
            patch.object(snapshot, "fetch_breadth",
                         return_value={"up": 3000, "down": 2000, "flat": 100}),
            patch.object(snapshot, "fetch_sectors", return_value=([], [])),
            patch.object(snapshot, "fetch_sentiment", return_value=sentiment or {}),
            patch.object(snapshot, "log"),
            patch.dict("os.environ", {"SNAPSHOT_SLOT": "10 7 * * *"}, clear=False),
        ):
            self.assertEqual(snapshot.main(), 0)
            return {row["date"]: row for row in snapshot.load_daily_rows()}

    def test_a_close_job_that_lands_next_morning_never_touches_the_daily_table(self):
        rows = self.run_main(
            datetime(2026, 9, 21, 10, 17), datetime(2026, 9, 21, 10, 16, 40), 3950.0
        )
        self.assertEqual(set(rows), {"2026-09-17", "2026-09-18"})
        with (self.data / "pulses" / "2026-09.csv").open(encoding="utf-8") as f:
            pulse = list(csv.DictReader(f))[-1]
        self.assertEqual((pulse["slot"], pulse["source"]), ("open", "live"))

    def test_a_job_after_midnight_writes_the_day_that_just_closed(self):
        rows = self.run_main(
            datetime(2026, 9, 22, 1, 41), datetime(2026, 9, 21, 16, 14, 2), 3950.0,
            {"limit_up": 44, "broken": 16, "limit_down": 46},
        )
        self.assertEqual(rows["2026-09-21"]["上证指数_close"], "3950.00")
        self.assertEqual(rows["2026-09-21"]["up"], "3000")
        self.assertNotIn("2026-09-22", rows)

    def test_a_failed_recheck_keeps_the_values_already_recorded(self):
        old = self.full_row("2026-09-21", "3950.00", up="2047", limit_up="44")
        new = {"date": "2026-09-21", "上证指数_close": "3950.01", "up": "", "limit_up": None}
        merged = snapshot.merge_daily(old, new)
        self.assertEqual(merged["上证指数_close"], "3950.01")
        self.assertEqual((merged["up"], merged["limit_up"]), ("2047", "44"))

    def test_streaks_count_consecutive_boards_not_days_in_a_window(self):
        # 2026-12-28 有一只是“12 天 6 板”，连续涨停只有 1 天
        ladder = snapshot.streak_ladder(["3", "2", "2", "2", "2", "2", "1", 1, ""])
        self.assertEqual(ladder, {3: 1, 2: 5, 1: 2})
        self.assertEqual(
            snapshot.streak_fields(ladder), {"max_streak": 3, "streak_2plus": 6}
        )

    def test_beijing_timezone_falls_back_without_tzdata(self):
        with patch.object(
            snapshot,
            "ZoneInfo",
            side_effect=snapshot.ZoneInfoNotFoundError("missing tzdata"),
        ):
            tz = snapshot.beijing_tz()
        self.assertEqual(tz.utcoffset(None), timedelta(hours=8))

    def test_pulse_is_idempotent_and_latest_json_is_numeric(self):
        row = {column: "" for column in snapshot.CSV_HEADER}
        row.update({
            "date": "2026-09-18",
            "上证指数_close": "3911.87",
            "上证指数_pct": "0.94",
            "amount_yi": "20771.0",
            "up": "4277",
        })

        with (
            patch.object(snapshot, "ROOT", self.root),
            patch.object(snapshot, "DATA_DIR", self.data),
        ):
            (self.data / "global.json").write_text(
                json.dumps({"schema_version": 1, "markets": []}), encoding="utf-8"
            )
            (self.data / "analysis.json").write_text(
                json.dumps({"schema_version": 1, "score": 0}), encoding="utf-8"
            )
            snapshot.append_pulse(row, "2026-09-18 10:05", "open")
            row["上证指数_close"] = "3912.00"
            path = snapshot.append_pulse(row, "2026-09-18 10:05", "open")
            snapshot.write_latest_json("2026-09-18 10:05")

        with path.open(encoding="utf-8") as f:
            pulses = list(csv.DictReader(f))
        payload = json.loads((self.data / "latest.json").read_text(encoding="utf-8"))

        self.assertEqual(len(pulses), 1)
        self.assertEqual(pulses[0]["上证指数_close"], "3912.00")
        self.assertEqual(pulses[0]["source"], "live")
        self.assertEqual(payload["latest_daily"]["indices"]["sh000001"]["close"], 3911.87)
        self.assertEqual(payload["latest_pulse"]["slot"], "open")
        self.assertEqual(payload["global"]["schema_version"], 1)
        self.assertEqual(payload["analysis"]["score"], 0)

    def test_external_headlines_are_escaped_as_markdown_text(self):
        escaped = snapshot.md_escape("[buy now](bad) | injected\nline")
        self.assertEqual(escaped, "\\[buy now\\](bad) \\| injected line")


if __name__ == "__main__":
    unittest.main()
