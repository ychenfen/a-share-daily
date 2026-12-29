import sys
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch


SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

import global_context  # noqa: E402


def markets(pct):
    return [
        {
            "code": code,
            "name": name,
            "region": region,
            "kind": "index",
            "close": 1000.0 + i,
            "pct": pct,
            "change": 10.0,
            "previous_close": 990.0,
        }
        for i, (code, name, region) in enumerate((
            ("SPX", "标普 500", "美国"),
            ("NDX", "纳斯达克", "美国"),
            ("DJIA", "道琼斯", "美国"),
            ("N225", "日经 225", "日本"),
            ("HSI", "恒生指数", "中国香港"),
        ))
    ]


def cross_assets(a50_pct=0.5, cnh_pct=-0.2, dxy_pct=-0.1):
    return [
        {"code": "A50", "close": 14500.0, "pct": a50_pct, "stale": False},
        {"code": "USDCNH", "close": 6.70, "pct": cnh_pct, "stale": False},
        {"code": "DXY", "close": 100.2, "pct": dxy_pct, "stale": False},
        {"code": "GOLD", "close": 4400.0, "pct": 0.8, "stale": False},
        {"code": "WTI", "close": 95.0, "pct": -1.2, "stale": False},
    ]


SINA_MACRO = (
    'var hq_str_znb_VIX="VIX恐慌指数,15.4400,0.61,4.11,,,2026-12-29,05:13:16,'
    '17.1400,14.8300,17.2900,15.4200,0";\n'
    'var hq_str_znb_NKY="日经225,60391.3000,444.03,0.74,2:12 AM,1759126320,2026-12-29,09:08:10,'
    '60295.2100,59947.2700,60587.7100,60290.5700,0";\n'
    'var hq_str_globalbd_us10yt="美国10年期国债,5.030,5.032,5.027,5.030,5.024,0,-0.1032,-0.0052,'
    '0,0,1798506487,2026-12-28,20:08:07,2036-11-15";\n'
)


class MacroSourceTests(unittest.TestCase):
    NOW = datetime(2026, 12, 29, 9, 30)

    def fetch(self, answers):
        """按网址里的关键字给假回答；没列出来的来源当成连不上。"""
        def fake(url, **kwargs):
            for key, answer in answers.items():
                if key in url:
                    return answer
            raise OSError("连不上")

        return patch.object(global_context, "fetch", side_effect=fake)

    def test_sina_quotes_carry_their_own_dates(self):
        with self.fetch({"sinajs": SINA_MACRO}):
            macro = global_context.fetch_macro(self.NOW)
            nikkei = global_context.fetch_nikkei(self.NOW)
        self.assertEqual(macro["vix"], {"date": "2026-12-29", "value": 15.44, "source": "新浪"})
        self.assertEqual(macro["us10y"], {"date": "2026-12-28", "value": 5.03, "source": "新浪"})
        self.assertEqual(nikkei["close"], 60391.3)
        self.assertAlmostEqual(nikkei["pct"], 0.7407, places=3)

    def test_a_frozen_source_is_skipped_for_the_next_one(self):
        # 2026-09-17 到 12-28，VIX 和美债一直停在同一天，却当成最新值参与评分
        frozen = SINA_MACRO.replace("2026-12-29,05:13:16", "2026-09-17,05:13:16").replace(
            "2026-12-28,20:08:07", "2026-09-17,20:08:07"
        )
        answers = {
            "sinajs": frozen,
            "cboe": "DATE,OPEN,HIGH,LOW,CLOSE\n12/23/2026,15.1,15.9,14.6,15.0\n"
                    "12/24/2026,14.9,15.3,14.5,14.82\n",
            "treasury.gov": 'Date,"1 Mo","10 Yr","30 Yr"\n12/28/2026,4.0,5.04,5.4\n'
                            '12/24/2026,4.0,5.01,5.4\n',
        }
        with self.fetch(answers):
            macro = global_context.fetch_macro(self.NOW)
        self.assertEqual(macro["vix"], {"date": "2026-12-24", "value": 14.82, "source": "CBOE"})
        self.assertEqual(macro["us10y"],
                         {"date": "2026-12-28", "value": 5.04, "source": "美国财政部"})

    def test_all_sources_down_means_nothing_not_an_old_number(self):
        with self.fetch({}):
            self.assertEqual(global_context.fetch_macro(self.NOW), {"vix": None, "us10y": None})
            self.assertIsNone(global_context.fetch_nikkei(self.NOW))

    def test_stale_numbers_are_shown_but_not_scored(self):
        def contribution(stale):
            analysis = global_context.analyze(
                markets(0.0),
                {"vix": {"value": 35.0, "stale": stale}, "us10y": {"value": 5.2, "stale": stale}},
                None, [], "2026-12-29 09:30",
            )
            return {
                item["label"]: item["contribution"] for item in analysis["signals"]
                if item["label"] in ("波动压力", "利率压力")
            }

        fresh, stale = contribution(False), contribution(True)
        self.assertEqual(len(fresh), 2)
        self.assertTrue(all(score < 0 for score in fresh.values()))
        self.assertEqual(set(stale.values()), {0})


class GlobalContextTests(unittest.TestCase):
    def test_news_deduplication_ignores_punctuation_and_near_duplicates(self):
        items = [
            {"title": "美联储加息落地：全球市场震荡", "source": "甲"},
            {"title": "美联储加息落地 全球市场震荡！", "source": "乙"},
            {"title": "美联储加息落地全球市场持续震荡科技股承压", "source": "丙"},
            {"title": "美联储加息落地全球市场震荡科技股持续承压", "source": "丁"},
            {"title": "WTI 原油下跌，商品市场重新定价", "source": "丙"},
        ]

        unique = global_context.dedupe_news(items)

        self.assertEqual(len(unique), 3)
        self.assertEqual(unique[0]["source"], "甲")
        self.assertNotIn("丁", {item["source"] for item in unique})

    def test_event_chains_map_headlines_to_market_confirmations(self):
        news = [
            {"title": "美联储加息后美元走强", "source": "甲", "link": "https://news.google.com/a"},
            {"title": "芯片与人工智能板块关注度上升", "source": "乙", "link": "https://news.google.com/b"},
        ]
        macro = {"us10y": {"value": 4.94, "stale": True}, "vix": {"value": 15.4}}

        events = global_context.classify_events(
            news,
            markets=markets(0.5),
            cross_assets=cross_assets(),
            macro=macro,
        )
        by_key = {item["key"]: item for item in events}

        self.assertIn("central_bank", by_key)
        self.assertIn("technology", by_key)
        self.assertEqual(by_key["central_bank"]["headline_count"], 1)
        self.assertEqual(by_key["central_bank"]["watch"][0]["value"], "4.94%")
        self.assertEqual(by_key["central_bank"]["watch"][0]["state"], "stale")
        self.assertIn("失效", by_key["technology"]["invalidation"])

    def test_sina_cross_assets_are_normalized_from_two_quote_layouts(self):
        raw = "\n".join([
            'var hq_str_hf_CHA50CFD="14484.500,,14484.000,14489.000,14489.000,14437.000,05:07:06,14482.000,14484.000,832305,19,6,2026-09-19,富时中国A50期货,50913";',
            'var hq_str_fx_susdcnh="04:59:59,6.6943,6.6963,6.694400,120,6.703800,6.704400,6.692400,6.6943,离岸人民币（香港）,-0.00,-0.0001,0.00179,,6.995700,6.693400,,2026-09-19";',
            'var hq_str_DINIW="05:10:48,100.2167,100.2167,100.2304,4021,100.2222,100.5659,100.1638,100.2167,美元指数,2026-09-19";',
            'var hq_str_hf_GC="4418.560,0.43,4415.900,4416.600,4439.800,4372.200,04:59:59,4399.700,4381.600,0,2,4,2026-09-19,纽约黄金,0";',
        ])

        parsed = global_context.parse_sina_cross_assets(raw)
        by_code = {item["code"]: item for item in parsed}

        self.assertEqual(set(by_code), {"A50", "USDCNH", "DXY", "GOLD"})
        self.assertAlmostEqual(by_code["A50"]["pct"], (14484.5 / 14482.0 - 1) * 100)
        self.assertAlmostEqual(by_code["USDCNH"]["previous_close"], 6.7038)
        self.assertEqual(by_code["GOLD"]["pct"], 0.43)

    def test_missing_cross_assets_reuse_only_matching_previous_values(self):
        current = cross_assets()[:2]
        previous = cross_assets()
        merged = global_context.merge_cross_asset_snapshots(current, previous)

        self.assertEqual(len(merged), 5)
        self.assertFalse(merged[0]["stale"])
        self.assertTrue(merged[-1]["stale"])

    def test_missing_markets_reuse_only_the_last_good_entries(self):
        current = markets(0.5)[:2]
        previous = markets(-0.5)
        merged = global_context.merge_market_snapshots(current, previous)

        self.assertEqual(len(merged), 5)
        self.assertFalse(merged[0]["stale"])
        self.assertFalse(merged[1]["stale"])
        self.assertTrue(merged[2]["stale"])

    def test_constructive_and_defensive_scenarios_separate(self):
        constructive = global_context.analyze(
            markets(1.5),
            {"vix": {"value": 13.0}, "us10y": {"value": 3.2}},
            {
                "上证指数_pct": "1.2",
                "up": "4200",
                "down": "900",
                "limit_up": "90",
                "limit_down": "2",
                "broken_rate": "12",
            },
            [{"title": "全球股市上涨，风险偏好提振"}],
            "2026-09-20 09:10",
        )
        defensive = global_context.analyze(
            markets(-2.5),
            {"vix": {"value": 35.0}, "us10y": {"value": 5.2}},
            {
                "上证指数_pct": "-2.0",
                "up": "500",
                "down": "4500",
                "limit_up": "8",
                "limit_down": "80",
                "broken_rate": "50",
            },
            [{"title": "市场暴跌，机构警告冲突风险"}],
            "2026-09-20 09:10",
        )

        self.assertGreaterEqual(constructive["score"], 25)
        self.assertEqual(constructive["stance"], "积极但不追高")
        self.assertLessEqual(defensive["score"], -25)
        self.assertEqual(defensive["stance"], "防守优先")

    def test_news_tone_has_bounded_low_weight(self):
        tone = global_context.news_tone([
            {"title": "市场上涨反弹并创新高"},
            {"title": "风险警告：通胀与加息压力"},
        ])
        self.assertGreaterEqual(tone["score"], -8)
        self.assertLessEqual(tone["score"], 8)
        self.assertGreater(tone["positive_hits"], 0)
        self.assertGreater(tone["negative_hits"], 0)

    def test_a50_and_fx_are_bounded_signals_while_commodities_are_context(self):
        result = global_context.analyze(
            markets(0),
            {"vix": {"value": 16.0}, "us10y": {"value": 4.0}},
            {"上证指数_pct": "0", "up": "2500", "down": "2500"},
            [],
            "2026-09-20 15:30",
            cross_assets=cross_assets(a50_pct=3, cnh_pct=-2, dxy_pct=-2),
        )
        signals = {item["label"]: item for item in result["signals"]}

        self.assertEqual(signals["A50 先行"]["contribution"], 8)
        self.assertEqual(signals["美元与人民币"]["contribution"], 8)
        self.assertNotIn("黄金", signals)
        self.assertNotIn("原油", signals)

    def test_stale_source_lowers_confidence(self):
        result = global_context.analyze(
            markets(0.5),
            {"vix": {"value": 16.0}, "us10y": {"value": 4.0}},
            {"上证指数_pct": "0.5", "up": "3000", "down": "2000"},
            [{"title": "全球市场上涨"}],
            "2026-09-20 15:30",
            health={"markets": {"status": "fresh"}, "vix": {"status": "stale"}},
        )

        self.assertEqual(result["confidence"], "中")

    def test_dashboard_contains_cross_market_and_risk_data(self):
        global_data = {
            "generated_at": "2026-09-20 09:10",
            "markets": markets(0.5),
            "cross_assets": cross_assets(),
            "macro": {"vix": {"value": 16.2}, "us10y": {"value": 4.1}},
        }
        analysis = {
            "score": 18,
            "stance": "谨慎偏多",
            "confidence": "高",
            "color": "#e05a47",
            "summary": "测试摘要",
        }
        svg = global_context.build_dashboard(global_data, analysis)

        self.assertIn("全球市场雷达", svg)
        self.assertIn("日经 225", svg)
        self.assertIn("VIX 波动率", svg)
        self.assertIn("跨资产先行带", svg)
        self.assertIn("USDCNH", svg)
        self.assertIn("谨慎偏多", svg)


if __name__ == "__main__":
    unittest.main()
