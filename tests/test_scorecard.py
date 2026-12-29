import sys
import unittest
from pathlib import Path


SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

import scorecard  # noqa: E402


class ScorecardTests(unittest.TestCase):
    def test_signal_ledger_captures_scored_cross_assets(self):
        row = scorecard.build_signal(
            {"slot": "night", "market_data_date": "2026-09-18"},
            {
                "generated_at": "2026-09-20 20:20",
                "score": 18,
                "stance": "谨慎偏多",
                "confidence": "高",
            },
            {
                "markets": [{"pct": 0.5}],
                "cross_assets": [
                    {"code": "A50", "pct": 0.3, "close": 14500},
                    {"code": "USDCNH", "pct": -0.2, "close": 6.7},
                    {"code": "DXY", "pct": -0.1, "close": 100.2},
                ],
                "macro": {},
                "health": {"cross_assets": {"status": "fresh"}},
            },
            {"date": "2026-09-18", "上证指数_close": "3911", "上证指数_pct": "0.9"},
        )

        self.assertEqual(row["a50_pct"], 0.3)
        self.assertEqual(row["usdcnh"], 6.7)
        self.assertEqual(row["dxy_pct"], -0.1)
        self.assertEqual(row["health"], "fresh")

    DAILY = [
        {"date": "2026-09-18", "上证指数_pct": "1.00"},
        {"date": "2026-09-21", "上证指数_pct": "-2.00"},
    ]

    def test_only_the_last_signal_before_the_open_is_a_forecast(self):
        signals = [
            {"captured_at": "2026-09-18 02:00", "slot": "night", "score": "-20"},
            {"captured_at": "2026-09-18 06:40", "slot": "overnight", "score": "20"},
            # 迟到的“开盘”定时器：盘中和收盘后才记下，已经看到答案，不算预测
            {"captured_at": "2026-09-18 11:20", "slot": "open", "score": "30"},
            {"captured_at": "2026-09-18 14:50", "slot": "open", "score": "40"},
            {"captured_at": "2026-09-18 18:10", "slot": "open", "score": "-10"},
            {"captured_at": "2026-09-21 05:10", "slot": "night", "score": "-20"},
            {"captured_at": "2026-09-21 20:30", "slot": "midday", "score": "15"},
        ]
        settled = scorecard.settle_signals(signals, self.DAILY)

        self.assertEqual(
            [(item["captured_at"], item["for_date"]) for item in settled],
            [
                ("2026-09-18 06:40", "2026-09-18"),
                ("2026-09-21 05:10", "2026-09-21"),
                ("2026-09-21 20:30", None),
            ],
        )
        self.assertEqual([item["return_1d"] for item in settled], [1.0, -2.0, None])
        self.assertEqual([item["hit_1d"] for item in settled[:2]], [True, True])
        self.assertEqual(settled[0]["return_3d"], None)

    def test_a_signal_captured_during_the_session_predicts_nothing(self):
        signals = [{"captured_at": "2026-09-21 09:20", "slot": "open", "score": "30"}]
        self.assertEqual(scorecard.settle_signals(signals, self.DAILY), [])

    def test_verdict_says_plainly_when_it_is_a_coin_flip(self):
        self.assertIn("不下结论", scorecard.verdict(6, 10))
        self.assertIn("和抛硬币分不开", scorecard.verdict(20, 46))
        self.assertIn("比抛硬币还差", scorecard.verdict(10, 50))
        self.assertIn("比抛硬币好", scorecard.verdict(40, 50))

    def test_small_samples_remain_collecting(self):
        result = scorecard.summarize([], "2026-09-20 16:00")
        svg = scorecard.build_svg(result)

        self.assertEqual(result["status"], "collecting")
        self.assertIsNone(result["hit_rate_1d"])
        self.assertIn("拒绝回填假胜率", svg)


if __name__ == "__main__":
    unittest.main()
