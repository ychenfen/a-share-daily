import sys
import unittest
from datetime import date, datetime
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

import market_clock as clock  # noqa: E402


def at(text):
    return datetime.strptime(text, "%Y-%m-%d %H:%M")


class MarketClockTests(unittest.TestCase):
    def test_late_close_job_next_morning_is_live_not_final(self):
        # 2026-12-08：前一天“收盘”定时器迟到到 10:17 才跑，行情已经是当天盘中
        now, quote = at("2026-12-08 10:17"), at("2026-12-08 10:16")
        self.assertEqual(clock.phase(now, quote), "live")
        self.assertEqual(clock.slot_for(now, quote), "open")

    def test_late_job_after_midnight_still_writes_the_day_that_closed(self):
        now, quote = at("2026-12-29 01:41"), at("2026-12-28 16:14")
        self.assertEqual(clock.phase(now, quote), "final")
        self.assertEqual(clock.slot_for(now, quote), "night")

    def test_slot_names_follow_the_real_time(self):
        close = at("2026-12-28 16:14")
        cases = [
            ("2026-12-28 10:05", at("2026-12-28 10:04"), "open"),
            ("2026-12-28 11:35", at("2026-12-28 11:30"), "midday"),
            ("2026-12-28 13:59", at("2026-12-28 13:58"), "midday"),
            ("2026-12-28 15:10", at("2026-12-28 15:05"), "close"),
            ("2026-12-28 20:20", close, "night"),
            ("2026-12-29 06:15", close, "overnight"),
            ("2026-12-29 04:59", close, "night"),
        ]
        for now, quote, slot in cases:
            with self.subTest(now=now):
                self.assertEqual(clock.slot_for(at(now), quote), slot)

    def test_nothing_is_written_when_the_feed_has_no_usable_time(self):
        now = at("2026-12-29 09:20")
        self.assertEqual(clock.phase(now, None), "unknown")
        self.assertEqual(clock.phase(now, at("2026-12-30 15:00")), "unknown")
        # 停在前一天盘中：接口卡住了，不能当收盘
        self.assertEqual(clock.phase(now, at("2026-12-28 14:20")), "unknown")
        self.assertEqual(clock.phase(now, at("2026-12-29 09:15")), "preopen")

    def test_breadth_only_belongs_to_a_day_until_the_feed_resets(self):
        friday = date(2026, 12, 25)
        monday = date(2026, 12, 28)
        self.assertTrue(clock.live_fields_match(at("2026-12-25 15:10"), friday))
        self.assertTrue(clock.live_fields_match(at("2026-12-26 13:00"), friday))
        self.assertTrue(clock.live_fields_match(at("2026-12-28 08:30"), friday))
        self.assertFalse(clock.live_fields_match(at("2026-12-28 09:00"), friday))
        self.assertFalse(clock.live_fields_match(at("2026-12-28 14:30"), monday))
        # 隔了一个工作日没取到，涨跌家数已经是别的日子的了
        self.assertFalse(clock.live_fields_match(at("2026-12-30 07:00"), monday))

    def test_quote_time_and_delay(self):
        self.assertEqual(clock.parse_quote_time("20261228161402"), datetime(2026, 12, 28, 16, 14, 2))
        self.assertIsNone(clock.parse_quote_time("2026"))
        self.assertIsNone(clock.parse_quote_time("20261399161402"))
        self.assertEqual(clock.planned_beijing("10 7 * * *"), "15:10")
        self.assertEqual(clock.planned_beijing("15 22 * * 1-5"), "06:15")
        self.assertEqual(clock.planned_beijing("auto"), "")
        self.assertEqual(clock.delay_minutes(at("2026-12-29 01:41"), "15:10"), 631)
        self.assertIsNone(clock.delay_minutes(at("2026-12-29 01:41"), ""))


if __name__ == "__main__":
    unittest.main()
