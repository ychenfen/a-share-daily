<div align="center">

# 📈 A-Share Pulse

**把 GitHub 提交图变成 A 股市场心电图。**

每天五次联动全球收盘、A 股盘中与新闻风险；零依赖、可审计、可直接 Fork。

<a href="https://github.com/ychenfen/a-share-daily/actions/workflows/daily.yml"><img alt="A-share market pulse" src="https://github.com/ychenfen/a-share-daily/actions/workflows/daily.yml/badge.svg"></a>
<a href="https://ychenfen.github.io/a-share-daily/"><img alt="Live dashboard" src="https://img.shields.io/badge/live-dashboard-ff5148"></a>
<img alt="Python 3.11+" src="https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white">
<img alt="Zero dependencies" src="https://img.shields.io/badge/dependencies-zero-2ea44f">
<a href="LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/license-MIT-blue.svg"></a>

[English](README.en.md) · 简体中文

</div>

<a href="https://ychenfen.github.io/a-share-daily/"><img alt="A-Share Pulse 市场天气台" src="assets/social-preview.png"></a>

> [!NOTE]
> **⚪ 休市 / 未开盘** · 目标日未开市或尚未产生行情，最近交易日 2026-12-10 · 最后检查 `2026-12-11 00:42`（北京时间）

[🌐 在线大屏](https://ychenfen.github.io/a-share-daily/) · [一键生成自己的版本](https://github.com/ychenfen/a-share-daily/generate) · [最新 JSON](data/latest.json) · [运行状态](data/status.json) · [完整历史](data/) · [数据字典](docs/DATA_SCHEMA.md) · [自动任务](https://github.com/ychenfen/a-share-daily/actions) · [讨论区](https://github.com/ychenfen/a-share-daily/discussions) · [路线图](ROADMAP.md) · [参与贡献](CONTRIBUTING.md)

## 为什么值得收藏

| 能力 | 你得到什么 |
| --- | --- |
| 🫀 五段市场脉搏 | 外围收盘 + A 股开盘、午间、收盘、夜间校验，不只是日终一个点 |
| 🧠 情绪温度计 | 涨跌家数、涨停/跌停、炸板率、最高连板和行业强弱 |
| 🟩 GitHub 风格日历 | 用红绿贡献格复刻近一年市场节奏，适合截图分享 |
| 🖥️ 在线研究大屏 | GitHub Pages 自动部署，手机和桌面都能直接查看 |
| 🌍 跨资产先行带 | A50、离岸人民币与美元指数低权重计分，黄金和原油保留为背景 |
| 🧭 事件传导链 | 新闻先去重分类，再映射宏观变量、A 股风格和可证伪条件 |
| 🗞️ 每日传播卡片 | 自动生成 1200×630 矢量简报，可下载、引用和转发 |
| 🧾 Git 原生数据湖 | 每次变化都有 diff，可追溯、可回滚，CSV/JSON 直接用于研究 |
| 🪶 零第三方依赖 | 只用 Python 标准库和 GitHub Actions，Fork 后无需服务器 |
| 🛡️ 质量门禁 | 每次推送前跑回归测试、schema 和重复日期检查 |

## 今日市场简报

<a href="https://ychenfen.github.io/a-share-daily/#share"><img alt="A-Share Pulse 每日市场简报" src="charts/daily_brief.svg"></a>

[打开可交互大屏](https://ychenfen.github.io/a-share-daily/) · [下载 SVG](charts/daily_brief.svg)

## 全球市场与策略雷达

![全球市场与跨市场风险温度](charts/global_dashboard.svg)

> **风险温度 +2 · 中性等待**（置信度：中）
> 多空线索接近平衡，等待价格、宽度或宏观压力出现更清晰方向。

| 市场 | 地区 | 收盘 | 涨跌幅 |
| --- | --- | ---: | ---: |
| 标普 500 | 美国 | 7121.12 | -1.89% |
| 纳斯达克 | 美国 | 23629.91 | -1.80% |
| 道琼斯 | 美国 | 49588.61 | -2.26% |
| 恒生指数 | 中国香港 | 22424.43 | -0.08% |
| 欧洲股票 ETF | 欧洲（美股代理） | 85.09 | -2.12% |
| 日经 225 | 日本 | 65018.95 | +1.38% |

### 跨资产先行带

> A50 与美元/人民币组合仅作低权重评分；黄金和原油只提供风险背景，不直接加减分。

| 资产 | 角色 | 最新值 | 涨跌幅 | 状态 |
| --- | --- | ---: | ---: | --- |
| 富时中国 A50 期货 | 低权重计分 | 12,615.20 | -0.41% | 最新 |
| 美元兑离岸人民币 | 低权重计分 | 6.6777 | +0.05% | 最新 |
| 美元指数 | 低权重计分 | 105.35 | +0.74% | 最新 |
| COMEX 黄金 | 背景观察 | 3,760.45 | -1.09% | 最新 |
| WTI 原油 | 背景观察 | 81.54 | -0.58% | 最新 |

> ⚠️ 数据降级：全球指数、VIX、美债10Y本轮未完全刷新，已尽量保留最近有效值。

### 风险温度拆解

| 信号 | 当前值 | 分数贡献 | 解释 |
| --- | --- | ---: | --- |
| A股动量 | 上证 +0.92% | +7.4 | 反映本地市场价格强弱 |
| 市场宽度 | 涨 5070 / 跌 476 | +16.6 | 上涨家数占优时提高风险偏好 |
| 短线情绪 | 涨停 56 / 跌停 1 / 炸板率 28.2% | +5.6 | 涨停扩散加分，炸板率过高扣分 |
| 外围股市 | 6 个市场均值 -1.13% | -7.9 | 衡量隔夜风险偏好共振 |
| A50 先行 | 富时 A50 -0.41% | -2.5 | 离岸期货只作低权重先行确认，避免重复计算 A 股现货动量 |
| 美元与人民币 | USD/CNH 6.6777 (+0.05%) / DXY 105.35 (+0.74%) | -4.3 | 美元走弱与人民币走强通常缓解外部流动性压力 |
| 波动压力 | VIX 15.44 | +0.0 | VIX 越高，全球避险需求通常越强 |
| 利率压力 | 美债 10Y 4.94% | -5.0 | 长端利率偏高时压制高估值资产 |
| 新闻语气 | 正向词 1 / 风险词 7 | -8.0 | 标题关键词只做低权重提示，不代替事实核验 |

### 事件传导链

> 去重标题只作为待验证线索；分类数量不是已确认事件，传导链也不直接参与评分。

| 事件线索 | 宏观传导 | A 股映射 | 观察指标 | 失效条件 |
| --- | --- | --- | --- | --- |
| 央行与利率（6 条） | 政策利率预期 → 美债收益率与美元 → 全球流动性 | 高估值成长、券商、地产与人民币敏感资产 | 美债10Y 4.94%（最近有效值） / 美元指数 105.35 / +0.74%（最新） / USD/CNH 6.6777 / +0.05%（最新） | 失效条件：若美债利率、美元与人民币没有同向确认，标题冲击可能只是短期噪音。 |
| 科技与产业（3 条） | 科技盈利与估值 → 全球成长风格 → 风险偏好扩散 | 半导体、算力、通信与其他高估值成长方向 | 纳斯达克 23,629.91 / -1.80%（最新） / 富时A50 12,615.20 / -0.41%（最新） / 美债10Y 4.94%（最近有效值） | 失效条件：若纳指走弱、A50 不确认或长端利率继续上行，主题热度不等于趋势。 |
| 商品与成本（3 条） | 商品价格 → 输入成本与通胀预期 → 企业利润分配 | 能源、化工、有色、航空运输与中下游成本敏感行业 | 原油 81.54 / -0.58%（最新） / 黄金 3,760.45 / -1.09%（最新） / 美债10Y 4.94%（最近有效值） | 失效条件：若现货代理价格未确认标题方向，暂不推断产业链利润迁移。 |
| 美元与人民币（2 条） | 美元与人民币 → 跨境流动性及进口成本 → 外资风险偏好 | 外资敏感权重、航空造纸、出口链与离岸中国资产 | 美元指数 105.35 / +0.74%（最新） / USD/CNH 6.6777 / +0.05%（最新） / 富时A50 12,615.20 / -0.41%（最新） | 失效条件：若 DXY 与 USD/CNH 背离，不能把单一汇率波动解释成统一资金方向。 |
| 国内政策与需求（1 条） | 国内政策预期 → 信用与需求 → 盈利修复和风险溢价 | 金融地产、基建、消费与顺周期方向 | 富时A50 12,615.20 / -0.41%（最新） / 恒生指数 22,424.43 / -0.08%（最新） / USD/CNH 6.6777 / +0.05%（最新） | 失效条件：若 A50、港股与人民币均未改善，政策标题仍需等待价格和数据验证。 |

### 研究观察

- 减少方向性预判，优先记录关键阈值被突破后的跟随信号。

### 新闻雷达

- [早报丨美联储如期加息25基点，点阵图料明年至少再加息两次；英伟达提交10Q报告，披露潜在重大罚款；博通指引超预期并新增200亿美元回购](https://news.google.com/rss/articles/CBMiYEFVX3lxTFA4eFAtXzZsWnRwLUJnQS1vTjRFckloVFNRdVhFaXlsVVFPdVIxb3l4SG9Kam1TU1N0NDRaQ28xZ0FhRkY4UHVGeEZhZHREaG5qYm5jVGd2ZlM4Z2pDd1FQMQ?oc=5) · 东方财富网
- [美联储加息靴子落地！超级央行周开启紧缩周期？丨20261210从华尔街到陆家嘴](https://news.google.com/rss/articles/CBMiUkFVX3lxTE96c1BPS2lkYnpnYmZOdDVqamRvbEh5Y0hUSGF5dHBDNVNoR1V5YjctWVhEM2hKMkx3Qm1WU1ZPbHJVVkxxa0Y1ckN1WXpyVHJ0aGc?oc=5) · 第一财经
- [25个基点，美联储年内第二次加息落地！黄金、美股怎么走？｜宅男财经](https://news.google.com/rss/articles/CBMiZ0FVX3lxTE93cmVWY2ZhWEIzX3duUEdveEpfRzZDRTFZTVhOSGsyYXJtZEVQTXdCbXJCakhLa2lSRUdBYmdNaURybXdOYUxkLU90M3FrTy1RUlE5M1pBeEdTMHFQSDE4RW1Icmt1Z1E?oc=5) · 中新经纬
- [世界黄金协会展望2027年黄金市场：货币政策走向成关键变量 金价仍具上行空间](https://news.google.com/rss/articles/CBMipAFBVV95cUxNY0FBN0FkNV9QQVpVVTJoc0Z0bkxNLVB2aUphVzFfVk5SYmp3YXlWOWZZWGF5c3lUd3RaSXE1M2NsWmhmT3o0aFRvSlBvbThURnpiV0tFRnd4dHJoRHoyTmpGeWljX0VlaXZMaFNmNHBxOXVzd2Z1Z3ozbXpLd3ZQV2t0TXpabllpbFhwb1hDamtXY1FBY3dpRGs4Znc5cEVtS2JXMA?oc=5) · Moomoo
- [美联储加息靴子落地，对你我钱袋子有何影响？专家解读](https://news.google.com/rss/articles/CBMikwFBVV95cUxPdjFXRGZBbEFvaVRKcVJvWkh3UGtseU1xOFhHRER2a2dSRFRsUXdLc0Nsdi1mSVV6Q0ZqWEYyLTcwbUxNaUl4bnVyNW16Z0xDbGp0ajRxdTd2TmdBVXhrelZ2SkJvUk5fci1pUmlQQ1NydUh4RWJzNTJzN1ZyRkNuTERBb0tmOEpONTRLQ1BFZ3BOMTg?oc=5) · 京报网
- [全球市场：美股三大指数近乎平收半导体、加密货币概念股走强美光科技涨超11%_国际市场_市场](https://news.google.com/rss/articles/CBMickFVX3lxTFBxWXhRMTZEei1DZGNSZXQxZ3plZVBRcFBYN29FODZqNng4MzNyajQyU1VnVTRPMlBCa21hNEJqZWlkTDk2djRDNFlUR0ZsOW9yRVpGR285bzh3dl9BZ0dQTVpxTXBqUVo4N3pISVEyTUJjdw?oc=5) · 中金在线

方法：透明规则评分：A股动量、市场宽度、短线情绪、外围股市、A50先行、美元与人民币、VIX、美债10Y和新闻标题低权重语气；黄金与原油只作背景，事件传导链不直接计分。

> 这是可审计的通用市场研究提示，不是个性化仓位或买卖建议。

## 信号成绩单

![风险信号前向验证](charts/signal_scorecard.svg)

> 1 日方向命中率 **45.8%**，当前有效样本 **356** 条。

方法：开盘/午间信号验证当日收盘，收盘/夜间信号验证下一交易日；同时持续结算 3 日和 5 日复合收益。

> 样本不足时不输出稳定性结论，历史表现也不代表未来收益。

## 走势

![近一年 A 股涨跌日历](charts/market_calendar.svg)

![上证指数](charts/sh000001.svg)

![创业板指](charts/sz399006.svg)

## 最近 10 个交易日

| 日期 | 上证 | 深成 | 创业板 | 沪深300 | 科创50 | 成交额(亿) | 涨/跌/平 | 涨停 | 跌停 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-12-10 | 3668.63<br>+0.92% | 10895.85<br>+2.14% | 2375.94<br>+3.11% | 4043.23<br>+1.19% | 1435.27<br>+3.93% | 10396 | 5070/476/111 | 56 | 1 |
| 2026-12-09 | 3635.07<br>-0.12% | 10667.45<br>-0.94% | 2304.29<br>-1.35% | 3995.85<br>-0.45% | 1381.00<br>+1.09% | 14218 | 1040/4509/108 | 53 | 7 |
| 2026-12-08 | 3606.37<br>+0.16% | 10647.59<br>+0.46% | 2304.77<br>+0.16% | 3991.42<br>-0.07% | 1341.11<br>+0.96% | 5840 | 4728/800/128 | 43 | 8 |
| 2026-12-07 | 3600.62<br>-0.50% | 10599.24<br>-0.95% | 2301.07<br>-2.25% | 3994.11<br>-0.29% | 1328.37<br>-2.40% | 15743 | 1582/3925/148 | 51 | 42 |
| 2026-12-04 | 3618.69<br>-1.24% | 10701.06<br>-3.03% | 2354.09<br>-4.48% | 4005.79<br>-1.33% | 1361.08<br>-1.60% | 20233 | 467/5158/30 | 37 | 57 |
| 2026-12-03 | 3664.02<br>-0.10% | 11035.20<br>-0.25% | 2464.51<br>-0.80% | 4059.93<br>-0.40% | 1383.20<br>-1.04% | 16283 | 3559/1904/190 | 88 | 15 |
| 2026-12-02 | 3667.76<br>+0.40% | 11062.43<br>+0.55% | 2484.30<br>+0.62% | 4076.09<br>-0.15% | 1397.74<br>+1.90% | 18183 | 3832/1631/189 | 85 | 0 |
| 2026-12-01 | 3653.22<br>-0.58% | 11001.46<br>-1.37% | 2469.09<br>-2.88% | 4082.27<br>-0.78% | 1371.68<br>-3.54% | 18996 | 1554/3952/144 | 65 | 16 |
| 2026-11-30 | 3674.49<br>+1.89% | 11153.74<br>+3.14% | 2542.18<br>+4.02% | 4114.32<br>+1.26% | 1422.00<br>+5.63% | 23237 | 4997/550/108 | 226 | 0 |
| 2026-11-27 | 3606.49<br>+3.73% | 10814.02<br>+7.24% | 2443.96<br>+11.61% | 4063.06<br>+4.17% | 1346.25<br>+15.07% | 19998 | 5456/182/15 | 417 | 0 |

完整历史在 [data/](data/) 目录，共 700 个交易日。

## 市场情绪

最新交易日 2026-12-10：

- 涨停 **56** 家，跌停 **1** 家
- 炸板 22 家，炸板率 **28.2%**（越高说明封板越不牢）
- 最高 **8** 连板，2 板及以上共 19 家

| 日期 | 涨停 | 跌停 | 炸板 | 炸板率 | 最高连板 | 连板家数 |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-12-10 | 56 | 1 | 22 | 28.2% | 8 | 19 |
| 2026-12-09 | 53 | 7 | 21 | 28.4% | 20 | 24 |
| 2026-12-08 | 43 | 8 | 11 | 20.4% | 12 | 16 |
| 2026-12-07 | 51 | 42 | 23 | 31.1% | 7 | 16 |
| 2026-12-04 | 37 | 57 | 27 | 42.2% | 11 | 17 |
| 2026-12-03 | 88 | 15 | 27 | 23.5% | 12 | 25 |
| 2026-12-02 | 85 | 0 | 29 | 25.4% | 11 | 41 |
| 2026-12-01 | 65 | 16 | 38 | 36.9% | 10 | 24 |
| 2026-11-30 | 226 | 0 | 34 | 13.1% | 13 | 151 |
| 2026-11-27 | 417 | 0 | 42 | 9.2% | 9 | 38 |

## 行业板块

2026-12-10 领涨与领跌各五个：

| | 行业 | 涨跌幅 | 主力净流入(亿) | 领涨股 |
| --- | --- | --- | --- | --- |
| 领涨 | 其他医疗服务 | +7.51% | 0.82 | 数字人 |
|  | 半导体设备 | +7.46% | 41.47 | 北方华创 |
|  | 半导体材料 | +7.30% | 15.68 | 臻宝科技 |
|  | 自然景区 | +6.27% | 2.69 | 峨眉山Ａ |
|  | 人工景区 | +5.53% | 1.18 | 云南旅游 |
| 领跌 | 核力发电 | -2.88% | -1.01 | 中国核电 |
|  | 电信运营商 | -1.24% | -0.02 | 中国电信 |
|  | 城商行Ⅲ | -0.49% | -2.09 | 上海银行 |
|  | 油气开采Ⅱ | -0.47% | -1.31 | 海南矿业 |
|  | 油气开采Ⅲ | -0.47% | -1.31 | 海南矿业 |

## 自动更新节奏

| 北京时间 | 记录内容 | 正式日线 |
| --- | --- | --- |
| 06:15 | 外围收盘：美股、日股、港股、VIX、美债与新闻 | 否 |
| 10:05 | 开盘脉搏：指数、成交额、涨跌家数 | 否 |
| 11:35 | 午间脉搏：上午收束状态 | 否 |
| 15:10 | 收盘快照：完整行情、情绪和行业排行 | 是 |
| 20:20 | 夜间校验：复核收盘数据与数据源健康 | 是 |

GitHub Actions 可能有数分钟调度延迟。休市日不会伪造行情，只刷新状态和审计日志。

## 数据与复用

```text
data/YYYY.csv          # 日线与收盘情绪，适合回测
data/pulses/YYYY-MM.csv # 日内四段观察，适合研究盘中演化
data/sectors.csv        # 行业领涨/领跌 Top 5
data/global.json         # 全球指数、A50、汇率、美元、黄金、原油、VIX 与美债
data/analysis.json       # 可解释风险温度、新闻与研究观察
data/scorecard.json      # 真实运行信号的前向验证成绩单
data/signals/YYYY.csv    # 每次风险信号的可审计原始记录
data/latest.json        # 程序最方便消费的聚合入口
data/status.json        # 最近任务与数据源健康状态
```

本地运行不需要安装依赖：

```bash
python3 scripts/snapshot.py
python3 scripts/global_context.py
python3 scripts/scorecard.py
python3 scripts/share_card.py
python3 scripts/chart.py
python3 -m unittest discover -s tests -v
python3 scripts/validate.py
```

想拥有自己的市场心电图，直接用模板生成仓库并开启 Actions 即可。更多字段说明见 [数据字典](docs/DATA_SCHEMA.md)。

## 数据来源与边界

指数行情来自腾讯行情公开接口；市场宽度、涨跌停池和行业排行来自东方财富公开接口。接口异常时保留上一份有效数据，并在 `status.json` 明确标记，不把空响应冒充成功。

全球指数来自腾讯公开行情，A50、离岸人民币、美元指数、黄金与原油来自新浪财经公开行情，宏观压力来自 FRED；新闻区只保留Google News RSS 的标题、来源和链接，不抓取或改写正文。

指数历史由 [scripts/backfill.py](scripts/backfill.py) 一次性回填。涨跌家数、涨停跌停、连板梯队这些是盘后快照，没有历史接口可回填，只能逐日累积，所以回填日期的这几列是空的。

> 本项目仅用于数据记录与技术研究，不构成投资建议。公开接口可能调整，请以交易所和数据服务商正式口径为准。

---

如果它帮你省下了整理行情的时间，欢迎点一个 ⭐。想一起完善信号、数据源或可视化，可以先到 [讨论区](https://github.com/ychenfen/a-share-daily/discussions) 交流，或从 [贡献指南](CONTRIBUTING.md) 开始。
