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
> **⚪ 休市 / 未开盘** · 目标日未开市或尚未产生行情，最近交易日 2026-12-28 · 最后检查 `2026-12-29 06:42`（北京时间）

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

> **风险温度 -17 · 谨慎防守**（置信度：中）
> 外部或内部风险信号偏多，短期更适合提高验证门槛。

| 市场 | 地区 | 收盘 | 涨跌幅 |
| --- | --- | ---: | ---: |
| 标普 500 | 美国 | 7418.97 | -0.16% |
| 纳斯达克 | 美国 | 25090.63 | -0.38% |
| 道琼斯 | 美国 | 50481.92 | -0.11% |
| 恒生指数 | 中国香港 | 22383.55 | -1.38% |
| 欧洲股票 ETF | 欧洲（美股代理） | 85.22 | -0.46% |
| 日经 225 | 日本 | 65018.95 | +1.38% |

### 跨资产先行带

> A50 与美元/人民币组合仅作低权重评分；黄金和原油只提供风险背景，不直接加减分。

| 资产 | 角色 | 最新值 | 涨跌幅 | 状态 |
| --- | --- | ---: | ---: | --- |
| 富时中国 A50 期货 | 低权重计分 | 12,582.18 | +0.51% | 最新 |
| 美元兑离岸人民币 | 低权重计分 | 6.6831 | +0.01% | 最新 |
| 美元指数 | 低权重计分 | 106.41 | -0.02% | 最新 |
| COMEX 黄金 | 背景观察 | 3,605.71 | -1.12% | 最新 |
| WTI 原油 | 背景观察 | 80.06 | -1.08% | 最新 |

> ⚠️ 数据降级：全球指数、VIX、美债10Y本轮未完全刷新，已尽量保留最近有效值。

### 风险温度拆解

| 信号 | 当前值 | 分数贡献 | 解释 |
| --- | --- | ---: | --- |
| A股动量 | 上证 -0.11% | -0.9 | 反映本地市场价格强弱 |
| 市场宽度 | 涨 2047 / 跌 3400 | -5.0 | 上涨家数占优时提高风险偏好 |
| 短线情绪 | 涨停 44 / 跌停 46 / 炸板率 26.7% | -3.7 | 涨停扩散加分，炸板率过高扣分 |
| 外围股市 | 6 个市场均值 -0.19% | -1.3 | 衡量隔夜风险偏好共振 |
| A50 先行 | 富时 A50 +0.51% | +3.1 | 离岸期货只作低权重先行确认，避免重复计算 A 股现货动量 |
| 美元与人民币 | USD/CNH 6.6831 (+0.01%) / DXY 106.41 (-0.02%) | +0.0 | 美元走弱与人民币走强通常缓解外部流动性压力 |
| 波动压力 | VIX 15.44 | +0.0 | VIX 越高，全球避险需求通常越强 |
| 利率压力 | 美债 10Y 4.94% | -5.0 | 长端利率偏高时压制高估值资产 |
| 新闻语气 | 正向词 1 / 风险词 3 | -4.0 | 标题关键词只做低权重提示，不代替事实核验 |

### 事件传导链

> 去重标题只作为待验证线索；分类数量不是已确认事件，传导链也不直接参与评分。

| 事件线索 | 宏观传导 | A 股映射 | 观察指标 | 失效条件 |
| --- | --- | --- | --- | --- |
| 央行与利率（6 条） | 政策利率预期 → 美债收益率与美元 → 全球流动性 | 高估值成长、券商、地产与人民币敏感资产 | 美债10Y 4.94%（最近有效值） / 美元指数 106.41 / -0.02%（最新） / USD/CNH 6.6831 / +0.01%（最新） | 失效条件：若美债利率、美元与人民币没有同向确认，标题冲击可能只是短期噪音。 |
| 美元与人民币（2 条） | 美元与人民币 → 跨境流动性及进口成本 → 外资风险偏好 | 外资敏感权重、航空造纸、出口链与离岸中国资产 | 美元指数 106.41 / -0.02%（最新） / USD/CNH 6.6831 / +0.01%（最新） / 富时A50 12,582.18 / +0.51%（最新） | 失效条件：若 DXY 与 USD/CNH 背离，不能把单一汇率波动解释成统一资金方向。 |
| 地缘与贸易（1 条） | 地缘风险 → 油金与波动率 → 通胀预期和风险偏好 | 黄金、能源、军工、航运与出口链风险敞口 | VIX 15.44（最近有效值） / 黄金 3,605.71 / -1.12%（最新） / 原油 80.06 / -1.08%（最新） | 失效条件：若 VIX、黄金和原油没有共振，事件尚未形成可交易的跨资产冲击。 |

### 研究观察

- 降低追涨优先级，重点观察 VIX、长端利率和跌停扩散是否继续恶化。

### 新闻雷达

- [美股前瞻\| 三大股指期货齐跌美军打击古巴引发避险OpenAI被曝营收增速已放缓_全球市场_财经](https://news.google.com/rss/articles/CBMiYEFVX3lxTE1jcHJCUmVmb3c5SzNjUTNSbGtaRHl4bFc5TDBHUmFxa1hKdkdqcV82cnBLR2ZkVk45bHNmSThyTml3V2R3Q0lZZWJzckFQa0lvM1VNeFdHYnVkdU1mNE5Oeg?oc=5) · 证券之星
- [2027年全球利率格局变了：美联储、欧洲央行和英国央行走向分化](https://news.google.com/rss/articles/CBMiW0FVX3lxTE5VWkdSaDB5RnBKQ3ExOV9Gdk9rWFlxY1I1Y0RhY3NIaVh1N21Ra0xBdmJwekdINWMyUC1iR2hZQ0sydW5BQmpiMDJSMFNGbnNKRVNPUU1LQ3U5ZEU?oc=5) · 汇通财经
- [波场TRON行业周报：圣诞行情暂缓市场跌势，量子威胁下降BTC冲击5万美元大关](https://news.google.com/rss/articles/CBMif0FVX3lxTE95Vkx4MWdpVkxoWFk3QnRwdXJrMEI2dVh1LVhvNllOelZmRVpZQTBwanJnU2x3SDRsSVF6Uko1WjdlTFd5UEk5TEpQMDA1b0VDSXlCT0R3U1Q2RjBMRXFTTFVPLV9yTm1sYWZRQy1Id040TEhsaVpxcWNILTg2cDg?oc=5) · PANews
- [海外研选日报1228 \| 高盛预计美联储明年1月加息，11月重启降息](https://news.google.com/rss/articles/CBMiowFBVV95cUxNaUJhNi14cGVtT0NFaFkwaW1MTGtHYTdxUTVOTDRkeGppdjM0YU5zLTdXbDNrWVNnajVHdzU2QXhqY0o2WVdVVzZqU1BfQVQ0a09GeGludTBYWnhfRnVSRGY2Y2Q0WGcyZ1F3YmVqWG44UWFQQlFoWElwaHhHN3E2eVZJdmNxUHJaY2VfYUNkQldIcDlyWTFPbGdEWjI5S1dXMVpB?oc=5) · 富途牛牛
- [美股年度收官战打响！标普500冲刺连续四年两位数涨幅 美联储12月纪要及1830亿美元美债拍卖重磅来袭](https://news.google.com/rss/articles/CBMiYEFVX3lxTE93cTh1dmdJVUxhMXBQd2ZGS0IyYTdOQWJmXzFWOHRleFFyZExPLVQtZUxYU09VSVFWMFAwSE1XWE5pLXdaUFhsRXBJVHlYN2JlNUlWMjRjTDh5LV8xcHpUOA?oc=5) · 证券之星
- [特朗普：美联储是美国的头号敌人 美议员：别卷入又一场战争！(行情)-更新中](https://news.google.com/rss/articles/CBMiVkFVX3lxTE9pNy1QZnpSQ3AzZE83TVpXZW1xUXdOaDR5Mnp6c3J4NHhoTkpSZHh0azN0Z0FwMGZHMng1Z2pzb2F1OUpkcGozQ1lyanhxRC1aOFM5el93?oc=5) · 中财网

方法：透明规则评分：A股动量、市场宽度、短线情绪、外围股市、A50先行、美元与人民币、VIX、美债10Y和新闻标题低权重语气；黄金与原油只作背景，事件传导链不直接计分。

> 这是可审计的通用市场研究提示，不是个性化仓位或买卖建议。

## 信号成绩单

![风险信号前向验证](charts/signal_scorecard.svg)

> 1 日方向命中率 **45.4%**，当前有效样本 **436** 条。

方法：开盘/午间信号验证当日收盘，收盘/夜间信号验证下一交易日；同时持续结算 3 日和 5 日复合收益。

> 样本不足时不输出稳定性结论，历史表现也不代表未来收益。

## 走势

![近一年 A 股涨跌日历](charts/market_calendar.svg)

![上证指数](charts/sh000001.svg)

![创业板指](charts/sz399006.svg)

## 最近 10 个交易日

| 日期 | 上证 | 深成 | 创业板 | 沪深300 | 科创50 | 成交额(亿) | 涨/跌/平 | 涨停 | 跌停 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-12-28 | 3553.67<br>-0.11% | 10274.88<br>-0.34% | 2194.40<br>+0.23% | 3899.96<br>-0.07% | 1212.07<br>-1.83% | 11346 | 2047/3400/205 | 44 | 46 |
| 2026-12-25 | 3557.74<br>-0.72% | 10310.05<br>-1.60% | 2189.33<br>-2.18% | 3902.84<br>-0.68% | 1234.62<br>-2.25% | 12265 | 747/4846/61 | 24 | 66 |
| 2026-12-24 | 3583.72<br>+0.14% | 10478.06<br>+0.39% | 2238.04<br>+0.48% | 3929.50<br>+0.00% | 1263.06<br>+1.35% | 11983 | 2972/2416/262 | 62 | 14 |
| 2026-12-23 | 3578.63<br>-0.68% | 10437.29<br>-1.73% | 2227.33<br>-2.52% | 3929.45<br>-0.68% | 1246.21<br>-2.67% | 13110 | 735/4859/58 | 32 | 24 |
| 2026-12-22 | 3603.06<br>-0.58% | 10621.37<br>-1.95% | 2284.84<br>-3.40% | 3956.55<br>-0.78% | 1280.35<br>-3.73% | 14340 | 1093/4458/101 | 32 | 22 |
| 2026-12-21 | 3624.26<br>+0.12% | 10833.03<br>+1.03% | 2365.32<br>+1.15% | 3987.46<br>-0.08% | 1329.98<br>-1.04% | 13599 | 4756/798/98 | 86 | 10 |
| 2026-12-18 | 3619.74<br>+0.10% | 10722.55<br>-0.84% | 2338.39<br>-1.19% | 3990.70<br>-0.05% | 1343.90<br>+0.28% | 13466 | 1653/3763/239 | 50 | 12 |
| 2026-12-17 | 3616.04<br>-0.17% | 10813.23<br>+0.07% | 2366.47<br>+0.31% | 3992.54<br>-0.07% | 1340.12<br>-0.27% | 13514 | 2760/2643/251 | 48 | 8 |
| 2026-12-16 | 3627.85<br>+0.01% | 10822.70<br>+0.47% | 2360.24<br>+1.33% | 4000.82<br>+0.24% | 1343.63<br>-0.01% | 11542 | 1629/3858/166 | 27 | 20 |
| 2026-12-15 | 3627.56<br>-0.14% | 10771.87<br>+0.21% | 2329.16<br>+0.28% | 3991.33<br>-0.17% | 1343.80<br>+0.80% | 13516 | 2161/3306/188 | 40 | 31 |

完整历史在 [data/](data/) 目录，共 712 个交易日。

## 市场情绪

最新交易日 2026-12-28：

- 涨停 **44** 家，跌停 **46** 家
- 炸板 16 家，炸板率 **26.7%**（越高说明封板越不牢）
- 最高 **12** 连板，2 板及以上共 9 家

| 日期 | 涨停 | 跌停 | 炸板 | 炸板率 | 最高连板 | 连板家数 |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-12-28 | 44 | 46 | 16 | 26.7% | 12 | 9 |
| 2026-12-25 | 24 | 66 | 15 | 38.5% | 8 | 8 |
| 2026-12-24 | 62 | 14 | 23 | 27.1% | 12 | 18 |
| 2026-12-23 | 32 | 24 | 18 | 36.0% | 12 | 13 |
| 2026-12-22 | 32 | 22 | 28 | 46.7% | 10 | 14 |
| 2026-12-21 | 86 | 10 | 31 | 26.5% | 10 | 13 |
| 2026-12-18 | 50 | 12 | 17 | 25.4% | 13 | 19 |
| 2026-12-17 | 48 | 8 | 27 | 36.0% | 14 | 11 |
| 2026-12-16 | 27 | 20 | 23 | 46.0% | 6 | 8 |
| 2026-12-15 | 40 | 31 | 28 | 41.2% | 6 | 10 |

## 行业板块

2026-12-28 领涨与领跌各五个：

| | 行业 | 涨跌幅 | 主力净流入(亿) | 领涨股 |
| --- | --- | --- | --- | --- |
| 领涨 | 通信线缆及配套 | +5.13% | 17.73 | 通鼎互联 |
|  | 种子 | +3.08% | 1.64 | 万向德农 |
|  | 玻纤制造 | +3.04% | 3.73 | 山东玻纤 |
|  | 纺织服装设备 | +2.58% | 1.01 | 泰坦股份 |
|  | 机床工具 | +2.56% | 5.59 | 日发精机 |
| 领跌 | 餐饮 | -7.56% | 0.08 | 全 聚 德 |
|  | 粘胶 | -5.11% | -0.17 | 吉林化纤 |
|  | 其他饰品 | -4.29% | -0.10 | ST瑞贝卡 |
|  | 钾肥 | -4.26% | -1.63 | 盐湖股份 |
|  | 白银 | -4.12% | -1.45 | 湖南白银 |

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
