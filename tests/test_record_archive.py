import csv
import gzip
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

import record_archive  # noqa: E402


class RecordArchiveTests(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.archive = Path(self.tempdir.name) / "archive"

    def tearDown(self):
        self.tempdir.cleanup()

    ZT_ITEM = {
        "c": "603960", "m": 1, "n": "克来机电", "p": 20460, "zdp": 10.0,
        "amount": 1300000000, "ltsz": 5000000000, "hs": 24.7, "lbc": 3,
        "zttj": {"days": 12, "ct": 6}, "fbt": 93500, "lbt": 93500, "fund": 100000000,
        "zbc": 0, "hybk": "自动化",
    }

    def pools(self, zt=(), zb=(), dt=(), qs=()):
        """按接口名给出四张名单；给 None 表示那个接口没取到。"""
        answers = {
            "getTopicZTPool": zt, "getTopicZBPool": zb,
            "getTopicDTPool": dt, "getTopicQSPool": qs,
        }

        def fake(date_compact, endpoint, *args, **kwargs):
            answer = answers[endpoint]
            return None if answer is None else list(answer)

        return patch.object(record_archive, "fetch_topic_pool", side_effect=fake)

    def test_a_failed_pool_fetch_is_not_recorded_as_an_empty_pool(self):
        # 2026-12-18 跌停和强势股接口失败，曾被当成“0 只”存了下来
        with (
            patch.object(record_archive, "ARCHIVE_DIR", self.archive),
            self.pools(zt=[self.ZT_ITEM], zb=[], dt=None, qs=[self.ZT_ITEM]),
        ):
            complete = record_archive.record_pools("2026-12-18", {"zb": 0, "dt": 12})
            self.assertFalse(complete)
            self.assertIsNone(record_archive.read_pool("2026-12-18", "dt"))
            self.assertEqual(len(record_archive.read_pool("2026-12-18", "zt")), 1)

    def test_an_empty_answer_that_contradicts_the_daily_row_is_refused(self):
        with (
            patch.object(record_archive, "ARCHIVE_DIR", self.archive),
            self.pools(zt=[self.ZT_ITEM], zb=[], dt=[], qs=[self.ZT_ITEM]),
        ):
            self.assertFalse(record_archive.record_pools("2026-12-18", {"zb": 0, "dt": 12}))
            self.assertIsNone(record_archive.read_pool("2026-12-18", "dt"))
            # 日表也说是 0 只，那就真的是 0 只
            self.assertTrue(record_archive.record_pools("2026-12-18", {"zb": 0, "dt": 0}))
            self.assertEqual(record_archive.read_pool("2026-12-18", "dt"), [])

    def test_expired_dates_answer_like_an_empty_market_and_are_refused(self):
        # 东财只留 14 个交易日，过期的日期也回答“0 只”
        with (
            patch.object(record_archive, "ARCHIVE_DIR", self.archive),
            self.pools(),
        ):
            self.assertFalse(record_archive.record_pools("2026-12-08", {"zb": 0, "dt": 0}))
            self.assertIsNone(record_archive.read_pool("2026-12-08", "zt"))

    def test_topic_pool_distinguishes_failure_from_zero(self):
        empty = json.dumps({"rc": 0, "data": {"tc": 0, "pool": []}})
        with patch.object(record_archive, "fast_fetch", return_value=empty):
            self.assertEqual(
                record_archive.fetch_topic_pool("20261228", "getTopicDTPool", "fund%3Aasc"), []
            )
        with (
            patch.object(record_archive, "fast_fetch", side_effect=OSError("断开")),
            patch.object(record_archive.time, "sleep"),
        ):
            self.assertIsNone(
                record_archive.fetch_topic_pool("20261228", "getTopicDTPool", "fund%3Aasc")
            )

    def test_a_list_with_repeats_is_fetched_again(self):
        def answer(*codes):
            return json.dumps(
                {"rc": 0, "data": {"tc": 3, "pool": [{"c": c, "n": f"名{c}"} for c in codes]}}
            )

        with patch.object(
            record_archive, "fast_fetch",
            side_effect=[answer("002889", "002889", "600868"),
                         answer("002889", "600868"),
                         answer("002889", "600868", "600058")],
        ) as fetched:
            pool = record_archive.fetch_topic_pool("20261225", "getTopicZTPool", "fbt%3Aasc")
        self.assertEqual([item["c"] for item in pool], ["002889", "600868", "600058"])
        self.assertEqual(fetched.call_count, 3)

    def test_beijing_exchange_codes_use_the_right_market(self):
        self.assertEqual(record_archive.code_to_secid("920001"), "0.920001")
        self.assertEqual(record_archive.code_to_secid("600000"), "1.600000")
        self.assertEqual(record_archive.code_to_secid("900901"), "1.900901")
        self.assertEqual(record_archive.code_to_tencent("920001"), "bj920001")
        self.assertEqual(record_archive.code_to_tencent("000001"), "sz000001")

    def test_yesterdays_list_must_be_yesterdays(self):
        rows = record_archive.parse_zt_rows("2026-12-07", [self.ZT_ITEM])
        with (
            patch.object(record_archive, "ARCHIVE_DIR", self.archive),
            patch.object(record_archive, "fetch_tencent_quotes", return_value={}),
        ):
            record_archive.write_csv_atomic(
                self.archive / "pools" / "2026-12-07_zt.csv", record_archive.ZT_HEADER, rows
            )
            # 前一个交易日是 12-08，手里只有 12-07 的名单：不能拿来当“昨日涨停”
            outcomes, regime = record_archive.compute_prev_zt_outcomes_and_regime(
                "2026-12-09", rows, [], [], prev_day="2026-12-08", use_live_quotes=False
            )
        self.assertEqual(outcomes, [])
        self.assertEqual(regime["prev_zt_cnt"], "")

    def test_a_suspended_stock_is_not_a_hundred_percent_loss(self):
        # 2026-12-01 的全筑股份、科蓝软件停牌，曾被记成开盘 -100%，还掺进平均溢价
        fields = [""] * 40
        fields[2], fields[3], fields[4], fields[5] = "600002", "3.48", "3.48", "0.00"
        fields[30], fields[32], fields[33], fields[34] = "20261201161402", "0.00", "0.00", "0.00"
        with patch.object(record_archive, "fast_fetch",
                          return_value='v_sh600002="' + "~".join(fields) + '";'):
            self.assertTrue(record_archive.fetch_tencent_quotes(["600002"])["600002"]["suspended"])
        with patch.object(record_archive, "fast_fetch",
                          return_value='{"data": {"code": "600002", "klines": []}}'):
            self.assertTrue(
                record_archive.fetch_daily_bar_for_date("600002", "2026-12-01")["suspended"])
        with patch.object(record_archive, "fast_fetch", return_value='{"data": null}'):
            self.assertIsNone(record_archive.fetch_daily_bar_for_date("600002", "2026-12-01"))

        quotes = {
            "600001": {"date": "2026-12-01", "open": 10.2, "high": 10.5, "low": 10.0,
                       "close": 10.4, "prev_close": 10.0, "pct": 4.0},
            "600002": {"date": "2026-12-01", "suspended": True},
        }
        items = [{**self.ZT_ITEM, "c": code, "lbc": 2} for code in ("600001", "600002")]
        with (
            patch.object(record_archive, "ARCHIVE_DIR", self.archive),
            patch.object(record_archive, "outcome_quotes", return_value=quotes),
        ):
            for day, kind, header, rows in (
                ("2026-11-30", "zt", record_archive.ZT_HEADER,
                 record_archive.parse_zt_rows("2026-11-30", items)),
                ("2026-12-01", "zt", record_archive.ZT_HEADER,
                 record_archive.parse_zt_rows("2026-12-01", items[:1])),
                ("2026-12-01", "zb", record_archive.ZB_HEADER, []),
                ("2026-12-01", "dt", record_archive.DT_HEADER, []),
            ):
                record_archive.write_csv_atomic(
                    self.archive / "pools" / f"{day}_{kind}.csv", header, rows)
            # 停牌的不列、不进平均，也不算“没取到”
            self.assertTrue(record_archive.record_prev_zt("2026-12-01", prev_day="2026-11-30"))
            with (self.archive / "prev_zt" / "2026-12-01.csv").open(encoding="utf-8") as f:
                rows = list(csv.DictReader(f))
            with (self.archive / "daily_regime.csv").open(encoding="utf-8") as f:
                regime = list(csv.DictReader(f))[-1]
        self.assertEqual([row["code"] for row in rows], ["600001"])
        self.assertEqual(regime["prev_zt_prem_pct"], "4.00")

    def test_parse_zt_and_compute_regime_big_loss_and_promotions(self):
        prev_zt = record_archive.parse_zt_rows(
            "2026-11-25",
            [
                {"c": "603960", "m": 1, "n": "克来机电", "p": 20460, "zdp": 10.0,
                 "amount": 1300000000, "ltsz": 5000000000, "hs": 24.7, "lbc": 3,
                 "zttj": {"days": 3, "ct": 3}, "fbt": 93500, "lbt": 93500, "fund": 100000000, "zbc": 0, "hybk": "自动化"},
                {"c": "002685", "m": 0, "n": "华东重机", "p": 10000, "zdp": 10.0,
                 "amount": 900000000, "ltsz": 4000000000, "hs": 18.0, "lbc": 2,
                 "zttj": {"days": 2, "ct": 2}, "fbt": 100500, "lbt": 100500, "fund": 50000000, "zbc": 1, "hybk": "机械"},
                {"c": "000001", "m": 0, "n": "首板示例", "p": 10000, "zdp": 10.0,
                 "amount": 500000000, "ltsz": 3000000000, "hs": 8.0, "lbc": 1,
                 "zttj": {"days": 1, "ct": 1}, "fbt": 94500, "lbt": 94500, "fund": 30000000, "zbc": 0, "hybk": "科技"},
            ],
        )
        today_zt = record_archive.parse_zt_rows(
            "2026-11-26",
            [
                {"c": "603960", "m": 1, "n": "克来机电", "p": 22510, "zdp": 10.02,
                 "amount": 1320000000, "ltsz": 5500000000, "hs": 23.7, "lbc": 4,
                 "zttj": {"days": 4, "ct": 4}, "fbt": 93200, "lbt": 93200, "fund": 120000000, "zbc": 0, "hybk": "自动化"},
            ],
        )

        mock_quotes = {
            "603960": {"date": "2026-11-26", "open": 21.11, "high": 22.51, "low": 20.26, "close": 22.51, "prev_close": 20.46, "pct": 10.02},
            "002685": {"date": "2026-11-26", "open": 9.80, "high": 10.10, "low": 9.10, "close": 9.20, "prev_close": 10.00, "pct": -8.00},
            "000001": {"date": "2026-11-26", "open": 10.20, "high": 10.50, "low": 9.90, "close": 10.10, "prev_close": 10.00, "pct": 1.00},
        }

        with (
            patch.object(record_archive, "ARCHIVE_DIR", self.archive),
            patch.object(record_archive, "fetch_tencent_quotes", return_value=mock_quotes),
        ):
            record_archive.write_csv_atomic(
                self.archive / "pools" / "2026-11-25_zt.csv",
                record_archive.ZT_HEADER,
                prev_zt,
            )
            outcomes, regime = record_archive.compute_prev_zt_outcomes_and_regime(
                "2026-11-26", today_zt, [], [], use_live_quotes=True
            )
            regime_path = record_archive.upsert_regime_row(regime)
            # Idempotent second upsert
            record_archive.upsert_regime_row(regime)

        self.assertEqual(len(outcomes), 3)
        self.assertEqual(regime["prev_lbc2_cnt"], 2)
        self.assertEqual(regime["prev_lbc2_dm_rate"], "50.0")
        self.assertEqual(regime["promote_3to4"], "100.0")
        self.assertEqual(regime["promote_2to3"], "0.0")
        self.assertEqual(regime["promote_1to2"], "0.0")
        self.assertEqual(regime["top_lbc_broken"], 0)

        with regime_path.open(encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["date"], "2026-11-26")

    def test_a_dead_site_is_skipped_for_the_rest_of_the_run(self):
        asked = []

        def fetch(url, *args):
            asked.append(url)
            if "dead" in url:
                raise OSError("断开")
            return "ok"

        with patch.object(record_archive, "_fetch", side_effect=fetch), \
                patch.dict(record_archive._FAILURES, clear=True):
            for i in range(10):
                with self.assertRaises(OSError):
                    record_archive.fast_fetch(f"https://dead.example/{i}")
            self.assertEqual(len(asked), record_archive.GIVE_UP_AFTER)
            self.assertEqual(record_archive.fast_fetch("https://alive.example/"), "ok")

    def test_five_minute_bars_fall_back_to_the_second_source(self):
        bar = {"day": "2026-12-14 09:35:00", "open": "6.840", "high": "6.940", "low": "6.770",
               "close": "6.770", "volume": "1255200", "amount": "8591314.0005"}
        other = {**bar, "day": "2026-12-15 09:35:00"}

        def fake(url, **kwargs):
            if "eastmoney" in url:
                raise OSError("断开")
            self.assertIn("symbol=sh600814", url)
            return json.dumps([bar, other])

        with patch.object(record_archive, "fast_fetch", side_effect=fake):
            rows = record_archive.fetch_5m_day_bars("1.600814", "600814", "2026-12-14")
        self.assertEqual(rows, [{
            "code": "600814", "time": "09:35", "open": "6.84", "close": "6.77", "high": "6.94",
            "low": "6.77", "vol": "12552", "amount": "8591314.00", "source": "sina",
        }])

    def test_record_intraday_5m_writes_valid_gzip_csv(self):
        fake_bars = [
            {"code": "SH000001", "time": "09:35", "open": "3600", "close": "3605",
             "high": "3608", "low": "3598", "vol": "100", "amount": "1000"},
        ]
        with (
            patch.object(record_archive, "ARCHIVE_DIR", self.archive),
            patch.object(record_archive, "fetch_5m_day_bars", return_value=fake_bars),
        ):
            res = record_archive.record_intraday_5m("2026-11-27", [], [])

        self.assertIsNotNone(res)
        path, n_sym, n_bars = res
        self.assertEqual(n_sym, 2)
        self.assertEqual(n_bars, 2)
        with gzip.open(path, "rt", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["time"], "09:35")

    def test_record_fenshi_1m_includes_auction_and_respects_priority_cap(self):
        fake_fenshi = [
            {"code": "603960", "time": "09:20", "open": "22.49", "price": "22.10",
             "high": "22.49", "low": "22.00", "vol": "0", "amount": "0.00", "avg_price": "20.460"},
            {"code": "603960", "time": "09:30", "open": "21.11", "price": "21.11",
             "high": "21.11", "low": "21.11", "vol": "27512", "amount": "58077832.00", "avg_price": "21.110"},
        ]
        zt_rows = [
            {"code": "603960", "lbc": "4", "fbt": "93200", "amount": "1320000000"},
            {"code": "000001", "lbc": "1", "fbt": "93500", "amount": "500000000"},
            {"code": "000002", "lbc": "1", "fbt": "100000", "amount": "400000000"},
        ]
        with (
            patch.object(record_archive, "ARCHIVE_DIR", self.archive),
            patch.object(record_archive, "fetch_fenshi_1m_day", return_value=fake_fenshi),
        ):
            res = record_archive.record_fenshi_1m(
                "2026-11-27", zt_rows, [], [], [], max_symbols=2
            )

        self.assertIsNotNone(res)
        path, ok_syms, n_rows = res
        # 3 indices + 2 capped stock symbols = 5 symbols
        self.assertEqual(ok_syms, 5)
        self.assertEqual(n_rows, 10)
        with gzip.open(path, "rt", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(rows[0]["time"], "09:20")
        self.assertEqual(rows[0]["avg_price"], "20.460")


if __name__ == "__main__":
    unittest.main()
