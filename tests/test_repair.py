import csv
import json
import sys
import tempfile
import unittest
from contextlib import ExitStack
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

import coverage  # noqa: E402
import record_archive  # noqa: E402
import repair  # noqa: E402
import snapshot  # noqa: E402

BEFORE = "2026-12-11"  # 前一个交易日，已经记全
DAYS = ["2026-12-14", "2026-12-15", "2026-12-16"]


def history():
    return {
        day: {"close": 99.0 + i, "pct": 1.0, "amount_yi": 5000.0}
        for i, day in enumerate([BEFORE, *DAYS])
    }


def zt_item(code="603960", streak=3):
    return {
        "c": code, "m": 1, "n": "示例", "p": 20460, "zdp": 10.0, "amount": 1, "ltsz": 1,
        "hs": 1, "lbc": streak, "zttj": {"days": 12, "ct": 6}, "fbt": 93500, "lbt": 93500,
        "fund": 1, "zbc": 0, "hybk": "自动化",
    }


class RepairTests(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.data = Path(self.tempdir.name) / "data"
        self.data.mkdir()
        self.calls = []
        with patch.object(snapshot, "DATA_DIR", self.data):
            for item in coverage.TIME_ITEMS:
                coverage.mark(BEFORE, item, "2026-12-12 01:00")

    def tearDown(self):
        self.tempdir.cleanup()

    def daily(self):
        with patch.object(snapshot, "DATA_DIR", self.data):
            return {row["date"]: row for row in snapshot.load_daily_rows()}

    def write_daily(self, *rows):
        with patch.object(snapshot, "DATA_DIR", self.data):
            for row in rows:
                full = {name: "" for name in snapshot.CSV_HEADER}
                full.update(row)
                snapshot.append_row(full)

    def full_row(self, day, close):
        row = {name: "1" for name in snapshot.CSV_HEADER}
        row.update({"date": day, "amount_yi": "10000.0", "broken": "0", "limit_down": "0"})
        for _, name in snapshot.INDEXES:
            row[f"{name}_close"], row[f"{name}_pct"] = f"{close:.2f}", "1.00"
        return row

    def run_repair(self, now, pools=None, ths=None, only=None, **parts):
        """各来源都用假的；pools 是 {日期: (涨停, 炸板, 跌停, 强势)}，没给的日子当成没取到。

        ths 是 {日期: 同花顺的涨停代码}，没给的日子当成第二来源连不上。
        """
        order = {"getTopicZTPool": 0, "getTopicZBPool": 1, "getTopicDTPool": 2, "getTopicQSPool": 3}

        def topic(date_compact, endpoint, *args, **kwargs):
            day = repair.dashed(date_compact)
            self.calls.append(day)
            answer = (pools or {}).get(day)
            return None if answer is None else list(answer[order[endpoint]])

        replaced = {
            "record_prev_zt": True, "record_lhb": True, "record_lhb_seats": True, "record_m5": True,
            **parts,
        }
        with ExitStack() as stack:
            stack.enter_context(patch.object(snapshot, "DATA_DIR", self.data))
            stack.enter_context(patch.object(record_archive, "ARCHIVE_DIR", self.data / "archive"))
            stack.enter_context(patch.object(record_archive, "fetch_topic_pool", side_effect=topic))
            stack.enter_context(patch.object(repair, "fetch_index_history", return_value=history()))
            stack.enter_context(patch.object(repair, "fetch_manifest", return_value={}))
            stack.enter_context(patch.object(repair, "fill_minute_pulses", return_value=0))
            stack.enter_context(patch.object(repair, "ths_limit_ups", side_effect=(ths or {}).get))
            for name, answer in replaced.items():
                stack.enter_context(patch.object(record_archive, name, return_value=answer))
            self.assertEqual(repair.run(now, only=only), 0)
            return coverage.load()

    ONE = ([zt_item()], [], [], [zt_item()])

    def test_a_mid_session_value_recorded_as_the_close_is_corrected(self):
        # 2026-12-16 13:59 的盘中点位曾被写成收盘
        self.write_daily(self.full_row(DAYS[0], 100.0), self.full_row(DAYS[1], 101.0),
                         self.full_row(DAYS[2], 95.5))
        table = self.run_repair(
            datetime(2026, 12, 17, 1, 40), {day: self.ONE for day in DAYS}
        )
        row = self.daily()[DAYS[2]]
        self.assertEqual(row["上证指数_close"], "102.00")
        self.assertEqual((row["limit_up"], row["max_streak"], row["streak_2plus"]), ("1", "3", "1"))
        self.assertEqual(coverage.missing(table, DAYS[2]), [])

    def test_a_missing_day_is_added_and_stays_open_until_it_is_complete(self):
        self.write_daily(self.full_row(DAYS[0], 100.0), self.full_row(DAYS[2], 102.0))
        table = self.run_repair(datetime(2026, 12, 17, 1, 40), {day: self.ONE for day in DAYS})
        row = self.daily()[DAYS[1]]
        self.assertEqual((row["上证指数_close"], row["amount_yi"]), ("101.00", "10000.0"))
        # 涨跌家数过后没有接口能查：空着，不编，也不算取全
        self.assertEqual(row["up"], "")
        self.assertIn("daily", coverage.missing(table, DAYS[1]))
        self.assertNotIn("daily", coverage.missing(table, DAYS[0]))

    def test_failures_are_retried_next_time_and_finished_work_is_not(self):
        self.write_daily(*[self.full_row(day, 100.0 + i) for i, day in enumerate(DAYS)])
        first = self.run_repair(
            datetime(2026, 12, 17, 1, 40), {DAYS[0]: self.ONE, DAYS[1]: self.ONE}, record_m5=False
        )
        self.assertEqual(coverage.missing(first, DAYS[0]), ["m5"])
        self.assertIn("pools", coverage.missing(first, DAYS[2]))
        self.calls.clear()
        second = self.run_repair(datetime(2026, 12, 17, 6, 40), {day: self.ONE for day in DAYS})
        self.assertEqual(set(self.calls), {DAYS[2]})
        self.assertEqual([coverage.missing(second, day) for day in DAYS], [[], [], []])
        self.assertEqual(second[DAYS[0]]["pools_at"], "2026-12-17 01:40")
        self.assertEqual(second[DAYS[2]]["pools_at"], "2026-12-17 06:40")

    def test_todays_dragon_tiger_list_is_not_final_before_nine(self):
        self.write_daily(*[self.full_row(day, 100.0 + i) for i, day in enumerate(DAYS)])
        pools = {day: self.ONE for day in DAYS}
        early = self.run_repair(datetime(2026, 12, 16, 18, 30), pools)
        self.assertEqual(coverage.missing(early, DAYS[2]), ["lhb", "seats"])
        late = self.run_repair(datetime(2026, 12, 16, 21, 30), pools)
        self.assertEqual(coverage.missing(late, DAYS[2]), [])

    def test_the_limit_up_list_is_checked_against_a_second_source(self):
        # 2026-12-08 上午 10:17 取的半截名单（43 只，收盘 108 只）曾被当成全天的
        self.write_daily(*[self.full_row(day, 100.0 + i) for i, day in enumerate(DAYS)])
        table = self.run_repair(
            datetime(2026, 12, 17, 1, 40), {day: self.ONE for day in DAYS},
            ths={
                DAYS[0]: {"603960"},
                DAYS[1]: {"603960", "600001"},
                DAYS[2]: {"603960", *(f"60000{i}" for i in range(1, 7))},
            },
        )
        self.assertEqual((table[DAYS[0]]["note"], bool(table[DAYS[0]]["pools_at"])), ("", True))
        self.assertIn("差 1 只（同花顺多 600001）", table[DAYS[1]]["note"])
        self.assertTrue(table[DAYS[1]]["pools_at"])
        self.assertIn("差 6 只", table[DAYS[2]]["note"])
        self.assertIn("pools", coverage.missing(table, DAYS[2]))

    def test_the_same_difference_twice_is_a_scope_change_not_a_bad_fetch(self):
        # 第二来源哪天改了口径，天天差一批，不能让名单和后面的内容永远不算取全
        self.write_daily(*[self.full_row(day, 100.0 + i) for i, day in enumerate(DAYS)])
        pools = {day: self.ONE for day in DAYS}
        theirs = {"603960", *(f"60000{i}" for i in range(1, 7))}
        first = self.run_repair(datetime(2026, 12, 17, 1, 40), pools, ths={DAYS[2]: theirs})
        self.assertIn("pools", coverage.missing(first, DAYS[2]))
        changed = self.run_repair(datetime(2026, 12, 17, 6, 40), pools,
                                  ths={DAYS[2]: theirs | {"600009"}})
        self.assertIn("pools", coverage.missing(changed, DAYS[2]))
        again = self.run_repair(datetime(2026, 12, 17, 10, 40), pools,
                                ths={DAYS[2]: theirs | {"600009"}})
        self.assertEqual(coverage.missing(again, DAYS[2]), [])
        self.assertIn("差 7 只", again[DAYS[2]]["note"])

    def test_asking_for_one_day_fills_its_gaps_or_redoes_a_complete_day(self):
        self.write_daily(*[self.full_row(day, 100.0 + i) for i, day in enumerate(DAYS)])
        pools = {day: self.ONE for day in DAYS}
        self.run_repair(datetime(2026, 12, 17, 1, 40), pools, record_m5=False)
        self.calls.clear()
        table = self.run_repair(datetime(2026, 12, 17, 6, 40), pools, only=DAYS[1])
        self.assertEqual((self.calls, table[DAYS[1]]["m5_at"]), ([], "2026-12-17 06:40"))
        self.assertEqual(table[DAYS[0]]["m5_at"], "")
        table = self.run_repair(datetime(2026, 12, 17, 10, 40), pools, only=DAYS[1])
        self.assertEqual(set(self.calls), {DAYS[1]})
        self.assertEqual(table[DAYS[1]]["pools_at"], "2026-12-17 10:40")

    def test_second_source_pages_and_partial_answers(self):
        def answer(total, *codes):
            return json.dumps({"data": {"page": {"total": total},
                                        "info": [{"code": code} for code in codes]}})
        with patch.object(record_archive, "fast_fetch",
                          side_effect=[answer(3, "1", "2"), answer(3, "3")]):
            self.assertEqual(repair.ths_limit_ups(DAYS[0]), {"1", "2", "3"})
        with patch.object(record_archive, "fast_fetch", side_effect=[answer(3, "1"), answer(3)]):
            self.assertIsNone(repair.ths_limit_ups(DAYS[0]))
        with patch.object(record_archive, "fast_fetch", side_effect=OSError("断开")):
            self.assertIsNone(repair.ths_limit_ups(DAYS[0]))

    def test_yesterdays_outcomes_wait_for_yesterdays_full_list(self):
        self.write_daily(*[self.full_row(day, 100.0 + i) for i, day in enumerate(DAYS)])
        table = self.run_repair(
            datetime(2026, 12, 17, 1, 40), {DAYS[0]: self.ONE, DAYS[2]: self.ONE}
        )
        # 12-15 的名单没取全，12-16 的“昨日涨停今日表现”就先不算
        self.assertIn("prev_zt", coverage.missing(table, DAYS[2]))

    def test_today_counts_as_finished_only_after_the_close(self):
        base = history()
        before_close = repair.finished_days(base, datetime(2026, 12, 16, 14, 50))
        after_close = repair.finished_days(base, datetime(2026, 12, 16, 15, 10))
        self.assertEqual(before_close, [BEFORE, *DAYS[:2]])
        self.assertEqual(after_close, [BEFORE, *DAYS])

    def test_index_history_parsers(self):
        em = repair.parse_em_index({"data": {"klines": [
            "2026-12-25,3557.64,503000000000", "2026-12-28,3553.67,488000000000"]}})
        self.assertAlmostEqual(em["2026-12-28"]["pct"], -0.1116, places=3)
        self.assertEqual(em["2026-12-28"]["amount_yi"], 4880.0)
        sina = repair.parse_sina_index([
            {"day": "2026-12-25", "close": "1234.621"}, {"day": "2026-12-28", "close": "1212.067"}])
        self.assertEqual(sina["2026-12-28"]["close"], 1212.07)
        self.assertIsNone(sina["2026-12-28"]["amount_yi"])
        self.assertEqual(repair.parse_em_index({"data": None}), {})
        sohu = repair.parse_sohu_index([{"status": 0, "hq": [[
            "2026-12-18", "3625.95", "3619.74", "3.70", "0.10%", "3603.73", "3641.24",
            "423009376", "62042716.00", "-"]]}])
        self.assertEqual(sohu, {"2026-12-18": {"close": 3619.74, "pct": 0.1, "amount_yi": 6204.2716}})
        self.assertEqual(repair.parse_sohu_index([]), {})

    def test_the_next_source_is_asked_when_one_fails_or_answers_nothing(self):
        def answer(url, **kwargs):
            if "eastmoney" in url:
                raise OSError("断开")
            if "sohu" in url:
                return "[]"
            return json.dumps([{"day": "2026-12-25", "close": "1234.621"},
                               {"day": "2026-12-28", "close": "1212.067"}])

        with patch.object(record_archive, "fast_fetch", side_effect=answer):
            self.assertEqual(repair.fetch_index_history("sh000688")["2026-12-28"]["close"], 1212.07)

    def test_open_and_midday_points_come_from_the_minute_line(self):
        def minutes(code):
            return {"2026-12-28": {
                "prec": 100.0, "10:05": (101.0, 2000.0), "11:30": (102.0, 4000.0),
                "15:00": (99.0, 6000.0),
            }}

        with (
            patch.object(snapshot, "DATA_DIR", self.data),
            patch.object(repair, "fetch_index_minutes", side_effect=minutes),
        ):
            self.assertEqual(repair.fill_minute_pulses(["2026-12-28"]), 2)
            self.assertEqual(repair.fill_minute_pulses(["2026-12-28"]), 0)
        with (self.data / "pulses" / "2026-12.csv").open(encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual([row["captured_at"] for row in rows],
                         ["2026-12-28 10:05", "2026-12-28 11:30"])
        self.assertEqual([row["slot"] for row in rows], ["open", "midday"])
        self.assertEqual({row["source"] for row in rows}, {"minute"})
        self.assertEqual((rows[0]["上证指数_close"], rows[0]["上证指数_pct"]), ("101.00", "1.00"))
        self.assertEqual(rows[0]["amount_yi"], "4000.0")
        self.assertEqual(rows[0]["up"], "")

    def test_tencent_five_day_minutes(self):
        payload = json.dumps({"data": {"sh000001": {"data": [
            {"date": "20261228", "prec": "3557.64", "data": [
                "0930 3550.00 100 1000000000.00", "1005 3560.00 300 210000000000.00",
                "1500 3553.67 900 488000000000.00"]}]}}})
        with patch.object(record_archive, "fast_fetch", return_value=payload):
            out = repair.fetch_index_minutes("sh000001")
        self.assertEqual(out["2026-12-28"]["10:05"], (3560.0, 2100.0))
        self.assertEqual(out["2026-12-28"]["prec"], 3557.64)


class CoverageTests(unittest.TestCase):
    def test_round_trip_and_summary(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(
            snapshot, "DATA_DIR", Path(folder)
        ):
            self.assertEqual(coverage.summary(), [])
            coverage.mark("2026-12-25", "pools", "2026-12-26 01:00")
            coverage.mark("2026-12-28", "pools", "2026-12-29 01:41")
            coverage.mark("2026-12-28", "lhb", "2026-12-29 01:41")
            table = coverage.load()
            table["2026-12-28"]["minute_symbols"] = "5221"
            table["2026-12-25"]["minute_symbols"] = "812"
            coverage.save(table)
            self.assertEqual(coverage.missing(coverage.load(), "2026-12-28"),
                             ["daily", "prev_zt", "seats", "m5"])
            items = {item["key"]: item for item in coverage.summary()}
        self.assertEqual((items["pools"]["done"], items["pools"]["days"]), (2, 2))
        self.assertEqual(items["lhb"]["missing"], ["2026-12-25"])
        self.assertEqual(items["minute_symbols"]["missing"], ["2026-12-25"])


if __name__ == "__main__":
    unittest.main()
