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
> **⚪ 休市 / 未开盘** · 目标日未开市或尚未产生行情，最近交易日 2026-12-14 · 最后检查 `2026-12-15 03:56`（北京时间）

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

> **风险温度 -10 · 谨慎防守**（置信度：中）
> 外部或内部风险信号偏多，短期更适合提高验证门槛。

| 市场 | 地区 | 收盘 | 涨跌幅 |
| --- | --- | ---: | ---: |
| 标普 500 | 美国 | 7029.67 | -0.52% |
| 纳斯达克 | 美国 | 23513.46 | -0.32% |
| 道琼斯 | 美国 | 48705.39 | -0.59% |
| 恒生指数 | 中国香港 | 22332.37 | +0.47% |
| 欧洲股票 ETF | 欧洲（美股代理） | 83.66 | -0.58% |
| 日经 225 | 日本 | 65018.95 | +1.38% |

### 跨资产先行带

> A50 与美元/人民币组合仅作低权重评分；黄金和原油只提供风险背景，不直接加减分。

| 资产 | 角色 | 最新值 | 涨跌幅 | 状态 |
| --- | --- | ---: | ---: | --- |
| 富时中国 A50 期货 | 低权重计分 | 12,603.90 | -0.49% | 最新 |
| 美元兑离岸人民币 | 低权重计分 | 6.6987 | +0.21% | 最新 |
| 美元指数 | 低权重计分 | 105.93 | +0.42% | 最新 |
| COMEX 黄金 | 背景观察 | 3,683.63 | -1.60% | 最新 |
| WTI 原油 | 背景观察 | 77.81 | +0.78% | 最新 |

> ⚠️ 数据降级：全球指数、VIX、美债10Y、新闻本轮未完全刷新，已尽量保留最近有效值。

### 风险温度拆解

| 信号 | 当前值 | 分数贡献 | 解释 |
| --- | --- | ---: | --- |
| A股动量 | 上证 +0.03% | +0.2 | 反映本地市场价格强弱 |
| 市场宽度 | 涨 3486 / 跌 1933 | +5.7 | 上涨家数占优时提高风险偏好 |
| 短线情绪 | 涨停 45 / 跌停 4 / 炸板率 45.1% | +1.2 | 涨停扩散加分，炸板率过高扣分 |
| 外围股市 | 6 个市场均值 -0.03% | -0.2 | 衡量隔夜风险偏好共振 |
| A50 先行 | 富时 A50 -0.49% | -2.9 | 离岸期货只作低权重先行确认，避免重复计算 A 股现货动量 |
| 美元与人民币 | USD/CNH 6.6987 (+0.21%) / DXY 105.93 (+0.42%) | -4.6 | 美元走弱与人民币走强通常缓解外部流动性压力 |
| 波动压力 | VIX 15.44 | +0.0 | VIX 越高，全球避险需求通常越强 |
| 利率压力 | 美债 10Y 4.94% | -5.0 | 长端利率偏高时压制高估值资产 |
| 新闻语气 | 正向词 2 / 风险词 4 | -4.0 | 标题关键词只做低权重提示，不代替事实核验 |

### 事件传导链

> 去重标题只作为待验证线索；分类数量不是已确认事件，传导链也不直接参与评分。

| 事件线索 | 宏观传导 | A 股映射 | 观察指标 | 失效条件 |
| --- | --- | --- | --- | --- |
| 央行与利率（7 条） | 政策利率预期 → 美债收益率与美元 → 全球流动性 | 高估值成长、券商、地产与人民币敏感资产 | 美债10Y 4.94%（最近有效值） / 美元指数 105.93 / +0.42%（最新） / USD/CNH 6.6987 / +0.21%（最新） | 失效条件：若美债利率、美元与人民币没有同向确认，标题冲击可能只是短期噪音。 |
| 科技与产业（4 条） | 科技盈利与估值 → 全球成长风格 → 风险偏好扩散 | 半导体、算力、通信与其他高估值成长方向 | 纳斯达克 23,513.46 / -0.32%（最新） / 富时A50 12,603.90 / -0.49%（最新） / 美债10Y 4.94%（最近有效值） | 失效条件：若纳指走弱、A50 不确认或长端利率继续上行，主题热度不等于趋势。 |
| 商品与成本（3 条） | 商品价格 → 输入成本与通胀预期 → 企业利润分配 | 能源、化工、有色、航空运输与中下游成本敏感行业 | 原油 77.81 / +0.78%（最新） / 黄金 3,683.63 / -1.60%（最新） / 美债10Y 4.94%（最近有效值） | 失效条件：若现货代理价格未确认标题方向，暂不推断产业链利润迁移。 |
| 通胀与就业（1 条） | 通胀与就业数据 → 降息路径与实际利率 → 估值折现率 | 成长估值、可选消费、资源品与利率敏感板块 | 美债10Y 4.94%（最近有效值） / 美元指数 105.93 / +0.42%（最新） / 纳斯达克 23,513.46 / -0.32%（最新） | 失效条件：若实际利率与美元反向运行，单条数据不应直接外推为持续风格切换。 |
| 美元与人民币（1 条） | 美元与人民币 → 跨境流动性及进口成本 → 外资风险偏好 | 外资敏感权重、航空造纸、出口链与离岸中国资产 | 美元指数 105.93 / +0.42%（最新） / USD/CNH 6.6987 / +0.21%（最新） / 富时A50 12,603.90 / -0.49%（最新） | 失效条件：若 DXY 与 USD/CNH 背离，不能把单一汇率波动解释成统一资金方向。 |
| 国内政策与需求（1 条） | 国内政策预期 → 信用与需求 → 盈利修复和风险溢价 | 金融地产、基建、消费与顺周期方向 | 富时A50 12,603.90 / -0.49%（最新） / 恒生指数 22,332.37 / +0.47%（最新） / USD/CNH 6.6987 / +0.21%（最新） | 失效条件：若 A50、港股与人民币均未改善，政策标题仍需等待价格和数据验证。 |

### 研究观察

- 降低追涨优先级，重点观察 VIX、长端利率和跌停扩散是否继续恶化。

### 新闻雷达

- [环球下周看点：多家央行料宣布加息 甲骨文、美光财报考验AI行情](https://news.google.com/rss/articles/CBMiSEFVX3lxTE1GVDJZT1Z4UzUxcEVZWW9aZjVQSi1wcy1ocXdCOXNPc3dmc0VkbExXcmoxMUMzMDREM1JRSUpFRGJMN3dURU9qRg?oc=5) · 财联社
- [【中国银河策略】超级央行周叠加G20峰会，紧缩交易能否降温？\|联邦基金利率\|美国经济\|CPI\|能源价格\|美联储](https://news.google.com/rss/articles/CBMickFVX3lxTFBWalNZMENMY1llWWdENWlncUZQbmpKaFlPRVphX1hBXzJjVDNUVUhIN0NYbmhyS0Z0WlU5NjlWMFBBNGpQazM4c2dPX2FaaC0xQmlwTkwwdlhSMHFPV1FHT2R3djZUTjFtYkVPZFI3dUdKUQ?oc=5) · 新浪财经
- [美股本周迎密集考验：鹰派美联储与AI投资疑虑夹击，甲骨文、美光财报及芯片听证会成焦点提供者智通财经](https://news.google.com/rss/articles/CBMicEFVX3lxTFBlcnlXWTIzM1JsQmYtVWIzSF9QeGZ3bHJlMmxobkJaYkhocVVhamtwVEVOYW1fUE1EbDZ4R1Z2dWFwN0JOTHlTdnYyUXNuWXNvSnVYMjRGM1dXWmxVbHo4Vks4R0prRFZCVkRQTDNxXzg?oc=5) · 英为财情 Investing.com
- [美伊局势突现新变数！美元恢复涨势、黄金失守3700，本周三大央行恐集体加息](https://news.google.com/rss/articles/CBMihAFBVV95cUxNTHVBNTBjOU9TQ3RaYlA4Z29sazk4VVExbWE2UThVTmxmZEFPTlA0QzFUWGtYVUNlQ2gxNlg5SE44NmNGNjBXMndzOWlvZGwzdUQ5MkJreWt1NVhWLWtqd242ZXJMdWZwcWJyemVxZW9TcFZnblVtQmxKTThVcXVya2xkWGE?oc=5) · FX168财经
- [科技股反弹，日韩股市双双走高，韩国KOSPI指数涨超2%，SK海力士涨超4%](https://news.google.com/rss/articles/CBMioAFBVV95cUxOZnlEelJrRXZZczJ6VE9wWFRFTHFuOFU2NXFlRXlIV2NpanZXaEs5OW9Bd2FZYmpzUXFWVFBJM0NMNTBCNDNBb0dSalFpXzMyQllXOHI4SGhtRHE5MVQ5a0ptYVVvdUEyd1pBbzRQeU5NNVcteGhDWFRDWU5pcGxZdjVITDEyQnBmcTBsbU41N1BqM0NVMzlFQkxMWllwTzhT?oc=5) · Sohu
- [黄金暴跌或已接近尾声？知名投行释重大信号:央行疯狂扫货，金价底部正在浮现！_金市直播](https://news.google.com/rss/articles/CBMiaEFVX3lxTFAxQ3htbkZfN3Z6YkFIcEhrR0s4U25aTVVTU2s1MFNhWHpfclk5dDlzeTRHSTc4eDhCcE4wdElFcmRyNnpnT05xNnFudklzbkhhcjNZNUtMaUR3NjZqRHRXTU5xNVlObDhl?oc=5) · 黄金网

方法：透明规则评分：A股动量、市场宽度、短线情绪、外围股市、A50先行、美元与人民币、VIX、美债10Y和新闻标题低权重语气；黄金与原油只作背景，事件传导链不直接计分。

> 这是可审计的通用市场研究提示，不是个性化仓位或买卖建议。

## 信号成绩单

![风险信号前向验证](charts/signal_scorecard.svg)

> 1 日方向命中率 **44.5%**，当前有效样本 **371** 条。

方法：开盘/午间信号验证当日收盘，收盘/夜间信号验证下一交易日；同时持续结算 3 日和 5 日复合收益。

> 样本不足时不输出稳定性结论，历史表现也不代表未来收益。

## 走势

![近一年 A 股涨跌日历](charts/market_calendar.svg)

![上证指数](charts/sh000001.svg)

![创业板指](charts/sz399006.svg)

## 最近 10 个交易日

| 日期 | 上证 | 深成 | 创业板 | 沪深300 | 科创50 | 成交额(亿) | 涨/跌/平 | 涨停 | 跌停 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-12-14 | 3630.10<br>+0.03% | 10761.06<br>+0.72% | 2324.44<br>+0.32% | 3999.61<br>+0.25% | 1332.27<br>-1.16% | 9913 | 3486/1933/236 | 45 | 4 |
| 2026-12-11 | 3625.59<br>-0.74% | 10669.33<br>-1.17% | 2310.97<br>-1.21% | 3990.78<br>-0.65% | 1348.58<br>-2.78% | 12997 | 2512/2967/177 | 50 | 6 |
| 2026-12-10 | 3668.63<br>+0.92% | 10895.85<br>+2.14% | 2375.94<br>+3.11% | 4043.23<br>+1.19% | 1435.27<br>+3.93% | 10396 | 5070/476/111 | 56 | 1 |
| 2026-12-09 | 3635.07<br>-0.12% | 10667.45<br>-0.94% | 2304.29<br>-1.35% | 3995.85<br>-0.45% | 1381.00<br>+1.09% | 14218 | 1040/4509/108 | 53 | 7 |
| 2026-12-08 | 3606.37<br>+0.16% | 10647.59<br>+0.46% | 2304.77<br>+0.16% | 3991.42<br>-0.07% | 1341.11<br>+0.96% | 5840 | 4728/800/128 | 43 | 8 |
| 2026-12-07 | 3600.62<br>-0.50% | 10599.24<br>-0.95% | 2301.07<br>-2.25% | 3994.11<br>-0.29% | 1328.37<br>-2.40% | 15743 | 1582/3925/148 | 51 | 42 |
| 2026-12-04 | 3618.69<br>-1.24% | 10701.06<br>-3.03% | 2354.09<br>-4.48% | 4005.79<br>-1.33% | 1361.08<br>-1.60% | 20233 | 467/5158/30 | 37 | 57 |
| 2026-12-03 | 3664.02<br>-0.10% | 11035.20<br>-0.25% | 2464.51<br>-0.80% | 4059.93<br>-0.40% | 1383.20<br>-1.04% | 16283 | 3559/1904/190 | 88 | 15 |
| 2026-12-02 | 3667.76<br>+0.40% | 11062.43<br>+0.55% | 2484.30<br>+0.62% | 4076.09<br>-0.15% | 1397.74<br>+1.90% | 18183 | 3832/1631/189 | 85 | 0 |
| 2026-12-01 | 3653.22<br>-0.58% | 11001.46<br>-1.37% | 2469.09<br>-2.88% | 4082.27<br>-0.78% | 1371.68<br>-3.54% | 18996 | 1554/3952/144 | 65 | 16 |

完整历史在 [data/](data/) 目录，共 702 个交易日。

## 市场情绪

最新交易日 2026-12-14：

- 涨停 **45** 家，跌停 **4** 家
- 炸板 37 家，炸板率 **45.1%**（越高说明封板越不牢）
- 最高 **9** 连板，2 板及以上共 18 家

| 日期 | 涨停 | 跌停 | 炸板 | 炸板率 | 最高连板 | 连板家数 |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-12-14 | 45 | 4 | 37 | 45.1% | 9 | 18 |
| 2026-12-11 | 50 | 6 | 15 | 23.1% | 22 | 19 |
| 2026-12-10 | 56 | 1 | 22 | 28.2% | 8 | 19 |
| 2026-12-09 | 53 | 7 | 21 | 28.4% | 20 | 24 |
| 2026-12-08 | 43 | 8 | 11 | 20.4% | 12 | 16 |
| 2026-12-07 | 51 | 42 | 23 | 31.1% | 7 | 16 |
| 2026-12-04 | 37 | 57 | 27 | 42.2% | 11 | 17 |
| 2026-12-03 | 88 | 15 | 27 | 23.5% | 12 | 25 |
| 2026-12-02 | 85 | 0 | 29 | 25.4% | 11 | 41 |
| 2026-12-01 | 65 | 16 | 38 | 36.9% | 10 | 24 |

## 行业板块

2026-12-14 领涨与领跌各五个：

| | 行业 | 涨跌幅 | 主力净流入(亿) | 领涨股 |
| --- | --- | --- | --- | --- |
| 领涨 | 输变电设备 | +4.47% | 6.74 | 望变电气 |
|  | 光伏主材 | +3.82% | 2.67 | 通威股份 |
|  | 综合乘用车 | +3.81% | 3.75 | 长城汽车 |
|  | 热力服务 | +3.66% | 0.89 | 大连热电 |
|  | 乘用车 | +3.61% | 13.86 | 长城汽车 |
| 领跌 | 彩电 | -3.08% | -2.15 | 海信视像 |
|  | 文化用品 | -2.77% | -0.12 | 明月镜片 |
|  | 人工景区 | -2.51% | -0.64 | 中青旅 |
|  | 横向通用软件 | -2.42% | -4.03 | 每日互动 |
|  | 冰洗 | -2.15% | -0.67 | TCL智家 |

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
