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

import record_fenshi_full as rff  # noqa: E402


class RecordFenshiFullTests(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.root = Path(self.tempdir.name)
        rff._EM_FAIL_STREAK = 0
        rff._EM_SKIP_UNTIL = 0.0

    def tearDown(self):
        self.tempdir.cleanup()

    def test_parse_em_trends_and_tencent_fallback(self):
        em_rows = rff.parse_em_trends_lines(
            "603960",
            [
                "2026-11-26 15:00,20.46,20.46,20.46,20.46,100,204600,20.460",
                "2026-11-27 09:20,22.49,22.10,22.49,22.00,0,0.00,20.460",
                "2026-11-27 09:30,21.11,21.11,21.11,21.11,27512,58077832.00,21.110",
            ],
            "2026-11-27",
        )
        self.assertEqual(len(em_rows), 2)
        self.assertEqual(em_rows[0]["time"], "09:20")
        self.assertEqual(em_rows[1]["avg_price"], "21.110")

        qq_payload = json.dumps({
            "data": {
                "sz002771": {
                    "data": {
                        "date": "20261127",
                        "data": [
                            "0930 10.00 100 100000.00",
                            "0931 10.20 300 304000.00",
                        ],
                    }
                }
            }
        })
        with patch.object(rff, "http_get", return_value=qq_payload):
            qq_rows = rff.fetch_fenshi_tencent("002771", "2026-11-27")
        self.assertEqual(len(qq_rows), 2)
        self.assertEqual(qq_rows[1]["time"], "09:31")
        self.assertEqual(qq_rows[1]["vol"], "200")
        self.assertEqual(qq_rows[1]["avg_price"], "10.133")

    def test_tencent_volume_is_always_in_lots(self):
        # 科创板给的是股（12,850 股 = 128.5 手），主板给的是手
        star = rff._parse_qq_minute_lines(
            "688981", ["0930 110.00 12850 1413500.00", "0931 110.10 32850 3615500.00"])
        self.assertEqual([row["vol"] for row in star], ["128.5", "200"])
        self.assertEqual([row["avg_price"] for row in star], ["110.000", "110.061"])
        main = rff._parse_qq_minute_lines(
            "600519", ["0930 1500.00 200 30000000.00", "0931 1501.00 500 75030000.00"])
        self.assertEqual([row["vol"] for row in main], ["200", "300"])
        self.assertEqual(main[1]["avg_price"], "1500.600")
        # 全天没有成交：不除零，价格照记
        idle = rff._parse_qq_minute_lines("600001", ["0930 5.00 0 0.00", "0931 5.00 0 0.00"])
        self.assertEqual([(row["vol"], row["avg_price"]) for row in idle], [("0", "5.00")] * 2)
        # 指数：3600 点 × 量 和成交额没有关系，不能拿来判断单位
        index = rff._parse_qq_minute_lines("SH000001", ["0930 3600.00 5000000 6000000000.00"])
        self.assertEqual((index[0]["vol"], index[0]["avg_price"]), ("5000000", ""))

    def test_shard_fetch_and_merge_pipeline_with_integrity_gate(self):
        symbols_path = self.root / "symbols.json"
        symbols_path.write_text(
            json.dumps({
                "date": "2026-11-27",
                "latest_market_date": "2026-11-27",
                "is_latest_day": True,
                "symbols": [
                    {"code": "SH000001", "secid": "1.000001", "name": "上证指数"},
                    {"code": "603960", "secid": "1.603960", "name": "克来机电"},
                    {"code": "002771", "secid": "0.002771", "name": "真视通"},
                    {"code": "002579", "secid": "0.002579", "name": "中京电子"},
                ],
            }),
            encoding="utf-8",
        )

        def fake_fetch(item, date_str, is_latest_day=True):
            c = item["code"]
            return c, "em", [
                {"code": c, "time": "09:25", "open": "10.00", "price": "10.00",
                 "high": "10.00", "low": "10.00", "vol": "0", "amount": "0.00", "avg_price": "10.000"},
                {"code": c, "time": "09:30", "open": "10.10", "price": "10.10",
                 "high": "10.10", "low": "10.10", "vol": "100", "amount": "101000.00", "avg_price": "10.100"},
            ]

        shards_dir = self.root / "shards"
        with patch.object(rff, "fetch_one_symbol", side_effect=fake_fetch):
            for idx in range(2):
                args = type("Args", (), {
                    "symbols": str(symbols_path),
                    "shard_index": idx,
                    "shard_total": 2,
                    "date": "2026-11-27",
                    "workers": 2,
                    "out": str(shards_dir / f"s{idx}" / f"shard_{idx}.csv.gz"),
                    "stats_out": str(shards_dir / f"s{idx}" / f"shard_{idx}.stats.json"),
                })()
                self.assertEqual(rff.cmd_fetch_shard(args), 0)

        out_dir = self.root / "release"
        m_args = type("Args", (), {
            "shards_dir": str(shards_dir),
            "date": "2026-11-27",
            "out_dir": str(out_dir),
            "min_symbols": 4,
            "min_coverage": 0.9,
        })()
        self.assertEqual(rff.cmd_merge(m_args), 0)

        manifest = json.loads((out_dir / "fenshi_all_2026-11-27.manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["recorded_symbols"], 4)
        self.assertEqual(manifest["total_rows"], 8)
        self.assertEqual(manifest["qq_fallback_codes"], [])
        self.assertEqual(manifest["auction_rows_0915_0925"], 4)
        self.assertEqual(len(manifest["sha256"]), 64)

        with gzip.open(out_dir / "fenshi_all_2026-11-27.csv.gz", "rt", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 8)

    def test_second_pass_replaces_tencent_rows_and_keeps_the_rest(self):
        items = [{"code": c, "secid": f"0.{c}"} for c in ("000001", "000002", "000003")]
        line = "2026-12-28 {},10,10.1,10.2,9.9,100,101000.00,10.050"

        def trends(secid, ndays):
            if secid == "0.000002":
                raise OSError("断开")
            last = "14:20" if secid == "0.000003" else "15:00"  # 000003 只给了半天
            return [line.format("09:20"), line.format("09:30"), line.format(last)]

        with (
            patch.object(rff, "request_em_trends", side_effect=trends),
            patch.object(rff, "EM_RETRY_PAUSE", 0),
        ):
            out = rff.upgrade_to_eastmoney(items, "2026-12-28", True, budget=5)
        self.assertEqual(list(out), ["000001"])
        self.assertEqual(out["000001"][0]["time"], "09:20")

    def test_second_pass_rests_after_a_run_of_failures_and_stops_on_budget(self):
        items = [{"code": f"{i:06d}", "secid": f"0.{i:06d}"} for i in range(50)]
        with (
            patch.object(rff, "request_em_trends", side_effect=OSError("断开")) as asked,
            patch.object(rff, "EM_RETRY_REST", 100),
        ):
            self.assertEqual(rff.upgrade_to_eastmoney(items, "2026-12-28", True, budget=60), {})
        self.assertEqual(asked.call_count, rff.EM_RETRY_STREAK)

    def test_detect_recent_trading_window_excludes_unclosed_intraday_date(self):
        payload = json.dumps({
            "data": {
                "trends": [
                    "2026-11-30 09:30,3600,3610,3615,3600,100,1000,3605",
                    "2026-11-30 15:00,3670,3674.49,3675,3670,200,2000,3650",
                    "2026-12-01 09:30,3644,3650,3655,3640,100,1000,3648",
                    "2026-12-01 10:35,3655,3658,3660,3652,120,1200,3652",
                ]
            }
        })
        with patch.object(rff, "http_get", return_value=payload):
            completed, raw_latest = rff.detect_recent_trading_window()
        self.assertEqual(completed, ["2026-11-30"])
        self.assertEqual(raw_latest, "2026-12-01")

    def test_fetch_fenshi_eastmoney_fast_exits_on_halted_or_latest_timeout(self):
        calls = []

        def fake_get_halted(url, **kwargs):
            calls.append(url)
            return json.dumps({"data": {"trends": []}})

        with patch.object(rff, "http_get", side_effect=fake_get_halted):
            rows = rff.fetch_fenshi_eastmoney("0.000001", "000001", "2026-12-01", is_latest_day=True)
        self.assertEqual(rows, [])
        self.assertEqual(len(calls), 1)

        calls.clear()

        def fake_get_rollover(url, **kwargs):
            calls.append(url)
            if "ndays=1" in url:
                return json.dumps({"data": {"trends": ["2026-12-02 09:30,10,10,10,10,1,10,10"]}})
            return json.dumps({"data": {"trends": ["2026-12-01 09:30,9.8,9.9,9.9,9.8,10,9900,9.900"]}})

        with patch.object(rff, "http_get", side_effect=fake_get_rollover):
            rows = rff.fetch_fenshi_eastmoney("0.000001", "000001", "2026-12-01", is_latest_day=True)
        self.assertEqual(len(rows), 1)
        self.assertEqual(len(calls), 2)


    def test_bj920_mapping_and_tencent_5d_backfill(self):
        self.assertEqual(rff.code_to_qq("920001"), "bj920001")
        self.assertEqual(rff.code_to_secid("920001"), "0.920001")
        qq_5d_payload = json.dumps({
            "data": {
                "sz002384": {
                    "data": [
                        {"date": "20261201", "data": ["0930 87.67 100 876700.00"]},
                        {"date": "20261130", "data": ["0930 83.61 100 836100.00", "0931 84.00 200 1676100.00"]},
                    ]
                }
            }
        })
        with patch.object(rff, "http_get", return_value=qq_5d_payload):
            hist_rows = rff.fetch_fenshi_tencent("002384", "2026-11-30", is_latest_day=False)
        self.assertEqual(len(hist_rows), 2)
        self.assertEqual(hist_rows[0]["price"], "83.61")
        self.assertEqual(hist_rows[1]["vol"], "100")


if __name__ == "__main__":
    unittest.main()
