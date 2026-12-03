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
> **🟢 盘中** · 午间脉搏已更新 · 最后检查 `2026-12-03 10:59`（北京时间）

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

> **风险温度 +12 · 谨慎偏多**（置信度：中）
> 风险偏好略占优，但信号并未形成全面共振。

| 市场 | 地区 | 收盘 | 涨跌幅 |
| --- | --- | ---: | ---: |
| 标普 500 | 美国 | 7401.26 | -0.04% |
| 纳斯达克 | 美国 | 24689.01 | -0.45% |
| 道琼斯 | 美国 | 51257.32 | +0.63% |
| 恒生指数 | 中国香港 | 22514.15 | -0.66% |
| 欧洲股票 ETF | 欧洲（美股代理） | 86.52 | +1.03% |
| 日经 225 | 日本 | 65018.95 | +1.38% |

### 跨资产先行带

> A50 与美元/人民币组合仅作低权重评分；黄金和原油只提供风险背景，不直接加减分。

| 资产 | 角色 | 最新值 | 涨跌幅 | 状态 |
| --- | --- | ---: | ---: | --- |
| 富时中国 A50 期货 | 低权重计分 | 12,908.49 | -0.60% | 最新 |
| 美元兑离岸人民币 | 低权重计分 | 6.6625 | -0.01% | 最新 |
| 美元指数 | 低权重计分 | 104.95 | +0.09% | 最新 |
| COMEX 黄金 | 背景观察 | 3,699.10 | +0.53% | 最新 |
| WTI 原油 | 背景观察 | 86.87 | -0.14% | 最新 |

> ⚠️ 数据降级：全球指数、VIX、美债10Y本轮未完全刷新，已尽量保留最近有效值。

### 风险温度拆解

| 信号 | 当前值 | 分数贡献 | 解释 |
| --- | --- | ---: | --- |
| A股动量 | 上证 +0.40% | +3.2 | 反映本地市场价格强弱 |
| 市场宽度 | 涨 3832 / 跌 1631 | +8.1 | 上涨家数占优时提高风险偏好 |
| 短线情绪 | 涨停 85 / 跌停 0 / 炸板率 25.4% | +11.0 | 涨停扩散加分，炸板率过高扣分 |
| 外围股市 | 6 个市场均值 +0.31% | +2.2 | 衡量隔夜风险偏好共振 |
| A50 先行 | 富时 A50 -0.60% | -3.6 | 离岸期货只作低权重先行确认，避免重复计算 A 股现货动量 |
| 美元与人民币 | USD/CNH 6.6625 (-0.01%) / DXY 104.95 (+0.09%) | -0.3 | 美元走弱与人民币走强通常缓解外部流动性压力 |
| 波动压力 | VIX 15.44 | +0.0 | VIX 越高，全球避险需求通常越强 |
| 利率压力 | 美债 10Y 4.94% | -5.0 | 长端利率偏高时压制高估值资产 |
| 新闻语气 | 正向词 0 / 风险词 2 | -4.0 | 标题关键词只做低权重提示，不代替事实核验 |

### 事件传导链

> 去重标题只作为待验证线索；分类数量不是已确认事件，传导链也不直接参与评分。

| 事件线索 | 宏观传导 | A 股映射 | 观察指标 | 失效条件 |
| --- | --- | --- | --- | --- |
| 央行与利率（2 条） | 政策利率预期 → 美债收益率与美元 → 全球流动性 | 高估值成长、券商、地产与人民币敏感资产 | 美债10Y 4.94%（最近有效值） / 美元指数 104.95 / +0.09%（最新） / USD/CNH 6.6625 / -0.01%（最新） | 失效条件：若美债利率、美元与人民币没有同向确认，标题冲击可能只是短期噪音。 |
| 商品与成本（2 条） | 商品价格 → 输入成本与通胀预期 → 企业利润分配 | 能源、化工、有色、航空运输与中下游成本敏感行业 | 原油 86.87 / -0.14%（最新） / 黄金 3,699.10 / +0.53%（最新） / 美债10Y 4.94%（最近有效值） | 失效条件：若现货代理价格未确认标题方向，暂不推断产业链利润迁移。 |
| 科技与产业（1 条） | 科技盈利与估值 → 全球成长风格 → 风险偏好扩散 | 半导体、算力、通信与其他高估值成长方向 | 纳斯达克 24,689.01 / -0.45%（最新） / 富时A50 12,908.49 / -0.60%（最新） / 美债10Y 4.94%（最近有效值） | 失效条件：若纳指走弱、A50 不确认或长端利率继续上行，主题热度不等于趋势。 |
| 美元与人民币（1 条） | 美元与人民币 → 跨境流动性及进口成本 → 外资风险偏好 | 外资敏感权重、航空造纸、出口链与离岸中国资产 | 美元指数 104.95 / +0.09%（最新） / USD/CNH 6.6625 / -0.01%（最新） / 富时A50 12,908.49 / -0.60%（最新） | 失效条件：若 DXY 与 USD/CNH 背离，不能把单一汇率波动解释成统一资金方向。 |

### 研究观察

- 保留进攻观察清单，同时以市场宽度和外围指数是否续强作为确认条件。

### 新闻雷达

- [骤然升温！美联储，加息大消息！重磅警示同步发出](https://news.google.com/rss/articles/CBMiYEFVX3lxTE1YYzlqYVI2YXBmODhkR3ptX1JEMWZVUEd6Wld4dEtpMHhqTXhOWTJmVnJ3VTkwYWNlUFgwNGpZdTdNbHpyQV9IT1Q5QWFEUU9PVE9PWlhHMnRFTGhTV0dYTA?oc=5) · 证券之星
- [全球市场突现分化！美联储加息50基点概率攀升 道指大涨逾400点、英伟达重挫 黄金强势反攻、比特币再失6万美元](https://news.google.com/rss/articles/CBMiiAFBVV95cUxOa0l5Mm9yZWV4R2ROc2M5MjdXWWNjN3FEa0NBTU5PLWluUFlfSEJqOHB3d1hkZGdwOXJ4ODBBeWZqNUlPTEhSQ0tsNEdYbE9tX1RKaWxHdl9nV0hLU3BGQTB6Y0JFREdJdmJLUk94UEp1UkhsZzhvcW1GYVVteEJjaklDTlY5dnJ3?oc=5) · Sohu
- [胡塞武装袭击致沙特主权基金大楼受损 贵金属价格重挫银价跌近5% \| 环球市场](https://news.google.com/rss/articles/CBMiSEFVX3lxTE5OSUdaUFM0Y254VGd1UU9iV0lQbXQ4Y18yQk9xUHFMNndUcjhiaVl1QzM1UjUwS3Rrb2lfZmFFRHFYcXo0OUxXZw?oc=5) · 财联社
- [中金 \| 贵金属：静待利率转机](https://news.google.com/rss/articles/CBMimwFBVV95cUxQb3hiQ2w2a09FOUc3aVpTZW50RUcyd1NZOEJ6MGE0eEs4bVNUUHIyNlpoU011aUZjVk9iME5Gc0RLTkgtb2hYYnpQSTA3VnRlT2MzVDN0ZU1rSnBCV25rUHp4dkpKRlhYeGFVTE1LdVdYNkFKS0ZkeERpbDYxYWdUTnVGYVdPelVOX3hMa1pMLUoxV2tRVV8tWGFPMA?oc=5) · 富途牛牛
- [高盛研报解读：美股估值持续下修，但 2027 年仍维持股债均衡超配](https://news.google.com/rss/articles/CBMilgFBVV95cUxNbXhRN052UERobGZ3RXgzOGdhcEdIa0pzT0U0Zjh3c3BEQjZKbFh1OTBod2RDbG00Yl9wMFlGa1JvYWR5WU53V2F0d3JwUGZuYXRlaFhOVzVTckxaaTIxWmlxTWJQRmJfQ1R4eUNBY2Vua2c3cEoyVlFXa1BOSHRySmp4SlFBVnB0OFpJYXZ6N2xSdkE5TXc?oc=5) · 深潮TechFlow
- [高盛2027年贵金属策略：黄金短期谨防大幅回撤，白银难再现逼空行情-市场参考](https://news.google.com/rss/articles/CBMiT0FVX3lxTE1pY2dxR0gxajRnVWZEWVVuMlp3TzhWSnNSNzRFYkE2cDZzWjRZN3NvMm92ZWNZaEsxa0N2ZlczV2hwM0Rhbzc4bjhkS3c2OGM?oc=5) · 金十数据

方法：透明规则评分：A股动量、市场宽度、短线情绪、外围股市、A50先行、美元与人民币、VIX、美债10Y和新闻标题低权重语气；黄金与原油只作背景，事件传导链不直接计分。

> 这是可审计的通用市场研究提示，不是个性化仓位或买卖建议。

## 信号成绩单

![风险信号前向验证](charts/signal_scorecard.svg)

> 1 日方向命中率 **44.6%**，当前有效样本 **323** 条。

方法：开盘/午间信号验证当日收盘，收盘/夜间信号验证下一交易日；同时持续结算 3 日和 5 日复合收益。

> 样本不足时不输出稳定性结论，历史表现也不代表未来收益。

## 走势

![近一年 A 股涨跌日历](charts/market_calendar.svg)

![上证指数](charts/sh000001.svg)

![创业板指](charts/sz399006.svg)

## 最近 10 个交易日

| 日期 | 上证 | 深成 | 创业板 | 沪深300 | 科创50 | 成交额(亿) | 涨/跌/平 | 涨停 | 跌停 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-12-02 | 3667.76<br>+0.40% | 11062.43<br>+0.55% | 2484.30<br>+0.62% | 4076.09<br>-0.15% | 1397.74<br>+1.90% | 18183 | 3832/1631/189 | 85 | 0 |
| 2026-12-01 | 3653.22<br>-0.58% | 11001.46<br>-1.37% | 2469.09<br>-2.88% | 4082.27<br>-0.78% | 1371.68<br>-3.54% | 18996 | 1554/3952/144 | 65 | 16 |
| 2026-11-30 | 3674.49<br>+1.89% | 11153.74<br>+3.14% | 2542.18<br>+4.02% | 4114.32<br>+1.26% | 1422.00<br>+5.63% | 23237 | 4997/550/108 | 226 | 0 |
| 2026-11-27 | 3606.49<br>+3.73% | 10814.02<br>+7.24% | 2443.96<br>+11.61% | 4063.06<br>+4.17% | 1346.25<br>+15.07% | 19998 | 5456/182/15 | 417 | 0 |
| 2026-11-13 | 3634.35<br>-0.59% | 10968.79<br>-2.05% | 2426.08<br>-3.32% | 4016.29<br>-0.68% | 1279.66<br>-2.30% | 16557 | 776/4805/67 | 37 | 33 |
| 2026-11-12 | 3655.83<br>-0.67% | 11197.98<br>-1.68% | 2509.43<br>-2.44% | 4043.93<br>-0.78% | 1309.84<br>+0.73% | 19321 | 883/4694/73 | 37 | 5 |
| 2026-11-11 | 3680.64<br>+0.46% | 11389.74<br>+1.32% | 2572.07<br>+3.11% | 4075.71<br>+0.41% | 1300.38<br>+2.80% | 16763 | 3572/1856/223 | 85 | 0 |
| 2026-11-10 | 3663.72<br>+0.08% | 11241.54<br>+0.86% | 2494.40<br>+1.46% | 4059.11<br>+0.07% | 1265.02<br>+0.64% | 15048 | 4305/1177/168 | 93 | 0 |
| 2026-11-06 | 3649.18<br>-1.10% | 11175.78<br>-2.57% | 2465.23<br>-3.96% | 4054.28<br>-1.44% | 1253.20<br>-2.60% | 16578 | 767/4793/90 | 32 | 15 |
| 2026-11-05 | 3689.91<br>+0.10% | 11471.09<br>+1.19% | 2566.80<br>+0.87% | 4113.41<br>+0.29% | 1286.68<br>+1.68% | 21180 | -/-/- | 84 | 0 |

完整历史在 [data/](data/) 目录，共 694 个交易日。

## 市场情绪

最新交易日 2026-12-02：

- 涨停 **85** 家，跌停 **0** 家
- 炸板 29 家，炸板率 **25.4%**（越高说明封板越不牢）
- 最高 **11** 连板，2 板及以上共 41 家

| 日期 | 涨停 | 跌停 | 炸板 | 炸板率 | 最高连板 | 连板家数 |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-12-02 | 85 | 0 | 29 | 25.4% | 11 | 41 |
| 2026-12-01 | 65 | 16 | 38 | 36.9% | 10 | 24 |
| 2026-11-30 | 226 | 0 | 34 | 13.1% | 13 | 151 |
| 2026-11-27 | 417 | 0 | 42 | 9.2% | 9 | 38 |
| 2026-11-13 | 37 | 33 | 21 | 36.2% | 18 | 12 |
| 2026-11-12 | 37 | 5 | 35 | 48.6% | 17 | 17 |
| 2026-11-11 | 85 | 0 | 19 | 18.3% | 16 | 24 |
| 2026-11-10 | 93 | 0 | 19 | 17.0% | 15 | 33 |
| 2026-11-06 | 32 | 15 | 14 | 30.4% | 13 | 15 |
| 2026-11-05 | 84 | 0 | 48 | 36.4% | 12 | 28 |

## 行业板块

2026-12-02 领涨与领跌各五个：

| | 行业 | 涨跌幅 | 主力净流入(亿) | 领涨股 |
| --- | --- | --- | --- | --- |
| 领涨 | 横向通用软件 | +5.79% | 12.17 | 山石网科 |
|  | 其他数字媒体 | +5.14% | 1.60 | 凡拓数创 |
|  | 通信应用增值服务 | +4.78% | 5.25 | 南凌科技 |
|  | IT服务Ⅲ | +4.75% | 34.53 | 常山北明 |
|  | IT服务Ⅱ | +4.75% | 34.53 | 常山北明 |
| 领跌 | 钨 | -4.39% | 3.60 | 中钨高新 |
|  | 钴 | -3.76% | -0.54 | 腾远钴业 |
|  | 教育运营及其他 | -3.72% | -0.85 | ST豆神 |
|  | 氨纶 | -2.59% | -0.15 | 华峰化学 |
|  | 电动乘用车 | -2.22% | -12.13 | 北汽蓝谷 |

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
