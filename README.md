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
> **⚪ 休市 / 未开盘** · 目标日未开市或尚未产生行情，最近交易日 2026-12-11 · 最后检查 `2026-12-13 17:39`（北京时间）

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

> **风险温度 -7 · 谨慎防守**（置信度：中）
> 外部或内部风险信号偏多，短期更适合提高验证门槛。

| 市场 | 地区 | 收盘 | 涨跌幅 |
| --- | --- | ---: | ---: |
| 标普 500 | 美国 | 7066.17 | +0.28% |
| 纳斯达克 | 美国 | 23587.96 | +1.09% |
| 道琼斯 | 美国 | 48993.88 | -0.31% |
| 恒生指数 | 中国香港 | 22227.41 | -0.88% |
| 欧洲股票 ETF | 欧洲（美股代理） | 84.14 | -0.04% |
| 日经 225 | 日本 | 65018.95 | +1.38% |

### 跨资产先行带

> A50 与美元/人民币组合仅作低权重评分；黄金和原油只提供风险背景，不直接加减分。

| 资产 | 角色 | 最新值 | 涨跌幅 | 状态 |
| --- | --- | ---: | ---: | --- |
| 富时中国 A50 期货 | 低权重计分 | 12,709.80 | +0.42% | 最新 |
| 美元兑离岸人民币 | 低权重计分 | 6.6840 | +0.01% | 最新 |
| 美元指数 | 低权重计分 | 105.49 | -0.18% | 最新 |
| COMEX 黄金 | 背景观察 | 3,754.47 | +0.23% | 最新 |
| WTI 原油 | 背景观察 | 76.82 | -6.21% | 最新 |

> ⚠️ 数据降级：全球指数、VIX、美债10Y本轮未完全刷新，已尽量保留最近有效值。

### 风险温度拆解

| 信号 | 当前值 | 分数贡献 | 解释 |
| --- | --- | ---: | --- |
| A股动量 | 上证 -0.74% | -5.9 | 反映本地市场价格强弱 |
| 市场宽度 | 涨 2512 / 跌 2967 | -1.7 | 上涨家数占优时提高风险偏好 |
| 短线情绪 | 涨停 50 / 跌停 6 / 炸板率 23.1% | +4.4 | 涨停扩散加分，炸板率过高扣分 |
| 外围股市 | 6 个市场均值 +0.25% | +1.8 | 衡量隔夜风险偏好共振 |
| A50 先行 | 富时 A50 +0.42% | +2.5 | 离岸期货只作低权重先行确认，避免重复计算 A 股现货动量 |
| 美元与人民币 | USD/CNH 6.6840 (+0.01%) / DXY 105.49 (-0.18%) | +0.7 | 美元走弱与人民币走强通常缓解外部流动性压力 |
| 波动压力 | VIX 15.44 | +0.0 | VIX 越高，全球避险需求通常越强 |
| 利率压力 | 美债 10Y 4.94% | -5.0 | 长端利率偏高时压制高估值资产 |
| 新闻语气 | 正向词 1 / 风险词 3 | -4.0 | 标题关键词只做低权重提示，不代替事实核验 |

### 事件传导链

> 去重标题只作为待验证线索；分类数量不是已确认事件，传导链也不直接参与评分。

| 事件线索 | 宏观传导 | A 股映射 | 观察指标 | 失效条件 |
| --- | --- | --- | --- | --- |
| 央行与利率（2 条） | 政策利率预期 → 美债收益率与美元 → 全球流动性 | 高估值成长、券商、地产与人民币敏感资产 | 美债10Y 4.94%（最近有效值） / 美元指数 105.49 / -0.18%（最新） / USD/CNH 6.6840 / +0.01%（最新） | 失效条件：若美债利率、美元与人民币没有同向确认，标题冲击可能只是短期噪音。 |
| 科技与产业（2 条） | 科技盈利与估值 → 全球成长风格 → 风险偏好扩散 | 半导体、算力、通信与其他高估值成长方向 | 纳斯达克 23,587.96 / +1.09%（最新） / 富时A50 12,709.80 / +0.42%（最新） / 美债10Y 4.94%（最近有效值） | 失效条件：若纳指走弱、A50 不确认或长端利率继续上行，主题热度不等于趋势。 |
| 地缘与贸易（1 条） | 地缘风险 → 油金与波动率 → 通胀预期和风险偏好 | 黄金、能源、军工、航运与出口链风险敞口 | VIX 15.44（最近有效值） / 黄金 3,754.47 / +0.23%（最新） / 原油 76.82 / -6.21%（最新） | 失效条件：若 VIX、黄金和原油没有共振，事件尚未形成可交易的跨资产冲击。 |
| 商品与成本（1 条） | 商品价格 → 输入成本与通胀预期 → 企业利润分配 | 能源、化工、有色、航空运输与中下游成本敏感行业 | 原油 76.82 / -6.21%（最新） / 黄金 3,754.47 / +0.23%（最新） / 美债10Y 4.94%（最近有效值） | 失效条件：若现货代理价格未确认标题方向，暂不推断产业链利润迁移。 |
| 美元与人民币（1 条） | 美元与人民币 → 跨境流动性及进口成本 → 外资风险偏好 | 外资敏感权重、航空造纸、出口链与离岸中国资产 | 美元指数 105.49 / -0.18%（最新） / USD/CNH 6.6840 / +0.01%（最新） / 富时A50 12,709.80 / +0.42%（最新） | 失效条件：若 DXY 与 USD/CNH 背离，不能把单一汇率波动解释成统一资金方向。 |

### 研究观察

- 降低追涨优先级，重点观察 VIX、长端利率和跌停扩散是否继续恶化。

### 新闻雷达

- [环球下周看点：多家央行料宣布加息 甲骨文、美光财报考验AI行情](https://news.google.com/rss/articles/CBMiSEFVX3lxTE1GVDJZT1Z4UzUxcEVZWW9aZjVQSi1wcy1ocXdCOXNPc3dmc0VkbExXcmoxMUMzMDREM1JRSUpFRGJMN3dURU9qRg?oc=5) · 财联社
- [【美股盘前】美伊冲突推升布油至90美元，沃什鹰派讲话压制市场情绪，存储芯片股普跌](https://news.google.com/rss/articles/CBMi1wFBVV95cUxQU0RzVEdvVm13T1VvSmxtVjNUb1lDQ3JsdlFZaEI3d1hLQVA1dzEzOF9QcWFZS2p5YmpsYl9ldUFlZzJnMHU1TkR2V0J4ZjhHanpGLV9zV0haSDRmOFJ4cHJBSExEUXp2VjJFbXJ3ZjI3TmpNOEVWSk0yZ3dYbGdMTGhHX1M5U3F6OVNtOWNtd29mb1Q2TVN1Z1pnLTVKME9CRmZsaUgwbkR4X01GcHViV2ZjUkdRanA2Y210aXdJdENaRWNyY0k0RGc4TEpPWi1odGQ1S1U1WQ?oc=5) · TradingKey
- [【美股盘前】英伟达财报点燃市场热情！存储芯片股集体上涨，英伟达上涨8%，Okta飙升19%](https://news.google.com/rss/articles/CBMi0AFBVV95cUxOci00aV92THJ3VGVXMzA5cDFkMGJKMFF4TFRIN0lmUUo4U0UzYjR5TnFoYUZzRW0wVGdIMjBTT0FGVlNPT0dnVEJMOXBJQlFqRE9rcjVhMU5zYXU1dWRnNW9aLUw1dUVXWGdWRmY4WnlyLVh3UzVLNTdzQjBPM1RQRGpZVlYweDBpSW1lUUVGMzNyM2FUTmROM0g2ajAxSHNkcm9nTGFBTTZhV2FXLXZHZUNHM0Z3d3daMHRKZXhFN0E0cExpaS1NdmlmSTlRTEFO?oc=5) · TradingKey
- [“超级央行周”来袭！三大央行利率决议、美国四大重磅数据来袭，美联储明年第三次加息预期升温](https://news.google.com/rss/articles/CBMikAFBVV95cUxPY0g2SWYtTGs4Y3NEUHk2RzF0Nk5yT2ZlUTJ0NFNmRVlVU1Y1OE4tTkkxd0ZBaUR3OE9oSkdXNVMxSzVnQzBfdS1VZ21YTlUtVlFhb0h2M0JiRGNNclkya3dvZ3ZncWlxenpaSmJTbzJDaFpkVUZqWkdBMFhKNHVna3NUUVNmUlg1RkpCRDN3WUY?oc=5) · FX168财经
- [黄金、白银，“过山车”！](https://news.google.com/rss/articles/CBMiXEFVX3lxTE5QTURQaUN4SnZYSmN3WHhSSTRSUlJGakVkTmxRa19mQ3VTZUNNRnpSbXdpUGJ2alZQTmdCQkZnY3NQYW1CQ3l6b0RVaE1BQ21FeHJ4MDdqZWRLdzVX?oc=5) · Moomoo
- [日经225 (.N225)讨论区- 股票评论- 股吧交流社区](https://news.google.com/rss/articles/CBMiYkFVX3lxTFBPNHlFYlhDSzd6TlBTeldMcGN4NEdjSDlocTB1ejlncGQ4MXRpWFZvODlSay1GTk4yOTI5YmtGOTE3eXlaM0JxSExaOHhJZWt1RkhZRHhBc1JXMHprcm1xdVhB?oc=5) · Moomoo

方法：透明规则评分：A股动量、市场宽度、短线情绪、外围股市、A50先行、美元与人民币、VIX、美债10Y和新闻标题低权重语气；黄金与原油只作背景，事件传导链不直接计分。

> 这是可审计的通用市场研究提示，不是个性化仓位或买卖建议。

## 信号成绩单

![风险信号前向验证](charts/signal_scorecard.svg)

> 1 日方向命中率 **46.0%**，当前有效样本 **359** 条。

方法：开盘/午间信号验证当日收盘，收盘/夜间信号验证下一交易日；同时持续结算 3 日和 5 日复合收益。

> 样本不足时不输出稳定性结论，历史表现也不代表未来收益。

## 走势

![近一年 A 股涨跌日历](charts/market_calendar.svg)

![上证指数](charts/sh000001.svg)

![创业板指](charts/sz399006.svg)

## 最近 10 个交易日

| 日期 | 上证 | 深成 | 创业板 | 沪深300 | 科创50 | 成交额(亿) | 涨/跌/平 | 涨停 | 跌停 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-12-11 | 3625.59<br>-0.74% | 10669.33<br>-1.17% | 2310.97<br>-1.21% | 3990.78<br>-0.65% | 1348.58<br>-2.78% | 12997 | 2512/2967/177 | 50 | 6 |
| 2026-12-10 | 3668.63<br>+0.92% | 10895.85<br>+2.14% | 2375.94<br>+3.11% | 4043.23<br>+1.19% | 1435.27<br>+3.93% | 10396 | 5070/476/111 | 56 | 1 |
| 2026-12-09 | 3635.07<br>-0.12% | 10667.45<br>-0.94% | 2304.29<br>-1.35% | 3995.85<br>-0.45% | 1381.00<br>+1.09% | 14218 | 1040/4509/108 | 53 | 7 |
| 2026-12-08 | 3606.37<br>+0.16% | 10647.59<br>+0.46% | 2304.77<br>+0.16% | 3991.42<br>-0.07% | 1341.11<br>+0.96% | 5840 | 4728/800/128 | 43 | 8 |
| 2026-12-07 | 3600.62<br>-0.50% | 10599.24<br>-0.95% | 2301.07<br>-2.25% | 3994.11<br>-0.29% | 1328.37<br>-2.40% | 15743 | 1582/3925/148 | 51 | 42 |
| 2026-12-04 | 3618.69<br>-1.24% | 10701.06<br>-3.03% | 2354.09<br>-4.48% | 4005.79<br>-1.33% | 1361.08<br>-1.60% | 20233 | 467/5158/30 | 37 | 57 |
| 2026-12-03 | 3664.02<br>-0.10% | 11035.20<br>-0.25% | 2464.51<br>-0.80% | 4059.93<br>-0.40% | 1383.20<br>-1.04% | 16283 | 3559/1904/190 | 88 | 15 |
| 2026-12-02 | 3667.76<br>+0.40% | 11062.43<br>+0.55% | 2484.30<br>+0.62% | 4076.09<br>-0.15% | 1397.74<br>+1.90% | 18183 | 3832/1631/189 | 85 | 0 |
| 2026-12-01 | 3653.22<br>-0.58% | 11001.46<br>-1.37% | 2469.09<br>-2.88% | 4082.27<br>-0.78% | 1371.68<br>-3.54% | 18996 | 1554/3952/144 | 65 | 16 |
| 2026-11-30 | 3674.49<br>+1.89% | 11153.74<br>+3.14% | 2542.18<br>+4.02% | 4114.32<br>+1.26% | 1422.00<br>+5.63% | 23237 | 4997/550/108 | 226 | 0 |

完整历史在 [data/](data/) 目录，共 701 个交易日。

## 市场情绪

最新交易日 2026-12-11：

- 涨停 **50** 家，跌停 **6** 家
- 炸板 15 家，炸板率 **23.1%**（越高说明封板越不牢）
- 最高 **22** 连板，2 板及以上共 19 家

| 日期 | 涨停 | 跌停 | 炸板 | 炸板率 | 最高连板 | 连板家数 |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-12-11 | 50 | 6 | 15 | 23.1% | 22 | 19 |
| 2026-12-10 | 56 | 1 | 22 | 28.2% | 8 | 19 |
| 2026-12-09 | 53 | 7 | 21 | 28.4% | 20 | 24 |
| 2026-12-08 | 43 | 8 | 11 | 20.4% | 12 | 16 |
| 2026-12-07 | 51 | 42 | 23 | 31.1% | 7 | 16 |
| 2026-12-04 | 37 | 57 | 27 | 42.2% | 11 | 17 |
| 2026-12-03 | 88 | 15 | 27 | 23.5% | 12 | 25 |
| 2026-12-02 | 85 | 0 | 29 | 25.4% | 11 | 41 |
| 2026-12-01 | 65 | 16 | 38 | 36.9% | 10 | 24 |
| 2026-11-30 | 226 | 0 | 34 | 13.1% | 13 | 151 |

## 行业板块

2026-12-11 领涨与领跌各五个：

| | 行业 | 涨跌幅 | 主力净流入(亿) | 领涨股 |
| --- | --- | --- | --- | --- |
| 领涨 | 其他养殖 | +8.63% | 0.93 | 天山生物 |
|  | 清洁小家电 | +4.48% | -3.75 | 欧圣电气 |
|  | 院线 | +4.20% | 0.81 | 横店影视 |
|  | 冰洗 | +4.17% | 0.90 | 长虹美菱 |
|  | 百货 | +4.16% | 2.57 | 南宁百货 |
| 领跌 | 白银 | -5.83% | -1.35 | 湖南白银 |
|  | 贵金属 | -4.87% | -6.60 | 山金国际 |
|  | 集成电路封测 | -4.67% | -10.43 | 华天科技 |
|  | 半导体设备 | -4.59% | 4.76 | 屹唐股份 |
|  | 黄金 | -4.58% | -5.25 | 山金国际 |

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
