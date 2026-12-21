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
> **⚪ 休市 / 未开盘** · 目标日未开市或尚未产生行情，最近交易日 2026-12-21 · 最后检查 `2026-12-22 05:09`（北京时间）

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

> **风险温度 +22 · 谨慎偏多**（置信度：中）
> 风险偏好略占优，但信号并未形成全面共振。

| 市场 | 地区 | 收盘 | 涨跌幅 |
| --- | --- | ---: | ---: |
| 标普 500 | 美国 | 7349.16 | +0.66% |
| 纳斯达克 | 美国 | 25017.28 | +0.52% |
| 道琼斯 | 美国 | 49799.83 | +0.45% |
| 恒生指数 | 中国香港 | 22214.80 | +0.95% |
| 欧洲股票 ETF | 欧洲（美股代理） | 83.52 | +1.09% |
| 日经 225 | 日本 | 65018.95 | +1.38% |

### 跨资产先行带

> A50 与美元/人民币组合仅作低权重评分；黄金和原油只提供风险背景，不直接加减分。

| 资产 | 角色 | 最新值 | 涨跌幅 | 状态 |
| --- | --- | ---: | ---: | --- |
| 富时中国 A50 期货 | 低权重计分 | 12,681.92 | -0.20% | 最新 |
| 美元兑离岸人民币 | 低权重计分 | 6.7093 | -0.04% | 最新 |
| 美元指数 | 低权重计分 | 106.21 | -0.16% | 最新 |
| COMEX 黄金 | 背景观察 | 3,634.83 | -1.17% | 最新 |
| WTI 原油 | 背景观察 | 81.77 | +1.34% | 最新 |

> ⚠️ 数据降级：全球指数、VIX、美债10Y本轮未完全刷新，已尽量保留最近有效值。

### 风险温度拆解

| 信号 | 当前值 | 分数贡献 | 解释 |
| --- | --- | ---: | --- |
| A股动量 | 上证 +0.12% | +1.0 | 反映本地市场价格强弱 |
| 市场宽度 | 涨 4756 / 跌 798 | +14.3 | 上涨家数占优时提高风险偏好 |
| 短线情绪 | 涨停 86 / 跌停 10 / 炸板率 26.5% | +9.4 | 涨停扩散加分，炸板率过高扣分 |
| 外围股市 | 6 个市场均值 +0.84% | +5.9 | 衡量隔夜风险偏好共振 |
| A50 先行 | 富时 A50 -0.20% | -1.2 | 离岸期货只作低权重先行确认，避免重复计算 A 股现货动量 |
| 美元与人民币 | USD/CNH 6.7093 (-0.04%) / DXY 106.21 (-0.16%) | +1.3 | 美元走弱与人民币走强通常缓解外部流动性压力 |
| 波动压力 | VIX 15.44 | +0.0 | VIX 越高，全球避险需求通常越强 |
| 利率压力 | 美债 10Y 4.94% | -5.0 | 长端利率偏高时压制高估值资产 |
| 新闻语气 | 正向词 0 / 风险词 2 | -4.0 | 标题关键词只做低权重提示，不代替事实核验 |

### 事件传导链

> 去重标题只作为待验证线索；分类数量不是已确认事件，传导链也不直接参与评分。

| 事件线索 | 宏观传导 | A 股映射 | 观察指标 | 失效条件 |
| --- | --- | --- | --- | --- |
| 央行与利率（4 条） | 政策利率预期 → 美债收益率与美元 → 全球流动性 | 高估值成长、券商、地产与人民币敏感资产 | 美债10Y 4.94%（最近有效值） / 美元指数 106.21 / -0.16%（最新） / USD/CNH 6.7093 / -0.04%（最新） | 失效条件：若美债利率、美元与人民币没有同向确认，标题冲击可能只是短期噪音。 |
| 商品与成本（4 条） | 商品价格 → 输入成本与通胀预期 → 企业利润分配 | 能源、化工、有色、航空运输与中下游成本敏感行业 | 原油 81.77 / +1.34%（最新） / 黄金 3,634.83 / -1.17%（最新） / 美债10Y 4.94%（最近有效值） | 失效条件：若现货代理价格未确认标题方向，暂不推断产业链利润迁移。 |
| 美元与人民币（3 条） | 美元与人民币 → 跨境流动性及进口成本 → 外资风险偏好 | 外资敏感权重、航空造纸、出口链与离岸中国资产 | 美元指数 106.21 / -0.16%（最新） / USD/CNH 6.7093 / -0.04%（最新） / 富时A50 12,681.92 / -0.20%（最新） | 失效条件：若 DXY 与 USD/CNH 背离，不能把单一汇率波动解释成统一资金方向。 |
| 通胀与就业（1 条） | 通胀与就业数据 → 降息路径与实际利率 → 估值折现率 | 成长估值、可选消费、资源品与利率敏感板块 | 美债10Y 4.94%（最近有效值） / 美元指数 106.21 / -0.16%（最新） / 纳斯达克 25,017.28 / +0.52%（最新） | 失效条件：若实际利率与美元反向运行，单条数据不应直接外推为持续风格切换。 |

### 研究观察

- 保留进攻观察清单，同时以市场宽度和外围指数是否续强作为确认条件。

### 新闻雷达

- [高利率没压垮美股，市场正在用严苛标尺筛选优质标的\|日本央行\|美联储\|欧央行\|V 型反转\|美股\|高利率\|基本面_新浪新闻](https://news.google.com/rss/articles/CBMiY0FVX3lxTE9KRkhSZlBadndtNlRiSDZqMkgyWE14LXZYcjJGZDFNTkx1VFJPTzhndkc5bkdRYUNCeFhRUWQxcDFTVXphdkVFaVdZNS1jYmZVYU5MNldYUFhfT28yNmFFNHVrRQ?oc=5) · 手机新浪网
- [美联储重磅决议倒计时！美元、黄金、美股及比特币面临关键考验，八大品种最新技术分析](https://news.google.com/rss/articles/CBMieEFVX3lxTE9pSU83RUc5YUMtRllFdTdHWjhDOXJQUFAzb1lxQmNtdl91VzNFUUEzai1NNVh3WDZCOUxmZllIbmFTaVpvRFlWSWdrbWk0QmE1cVoycks0eDV1NGNxWXRYTENzWGtSOGlaTks4SkF4Y3VBcnNmVUlMTw?oc=5) · FX168财经
- [明年一月，黄金将迎来38亿美元“被动买盘”](https://news.google.com/rss/articles/CBMiiAFBVV95cUxNUUhJcjhNR0FaLW1CM2d0NUpLbWUzdlJLQWlBQzRjbklfaElTaEVXd3FOYi1tc2p4czUtYVdYblRzXy1IV1ZDbVctVjVBWHgtc1FWX0tPVVlHdHFoM0lfd21pTWlzRkRSNHExZVZscVJKb1N6R2JWcHB3d1RsSGlkT1BJODlGM2Ro?oc=5) · 富途牛牛
- [2027黄金展望：油价、美元、央行购金联手，金价能否绝地反击？](https://news.google.com/rss/articles/CBMiXEFVX3lxTFBNOEdsQWo0UUlKcnNEV29DU2JCZHZZYnJibzFvRUJFRUxhM2Y3VkhlWFVfdjJtMUVUdXVsZUxrMjUweU9oOXd0NklPdHlEd2EzS3BzcVQxbW04OXBD?oc=5) · Moomoo
- [特朗普一句话引爆全球市场！道指狂飙1150点、油价暴跌5%，黄金重上4100，比特币却逆势失守7.5万](https://news.google.com/rss/articles/CBMieEFVX3lxTE5RNDRqQ2sxc25TOG5CdkFnaU15NUZreEtvRGJOWUE1UTFSMlk3WGhSVnlIX0VSU21lYy14emNIRnd6SzdnZFlnV0l1NzM5TDg5ajlJbmd6MzExaG9pS0ozMFhjT3N5WVBxSUNhRDBKamI2aUpTS0l5dQ?oc=5) · FX168财经
- [下周重磅日程：美联储最爱通胀指标来袭、Anthropic入纳指，圣诞行情会如约而至吗？](https://news.google.com/rss/articles/CBMiVkFVX3lxTE1EZXZmWmVfUjRILU9ZZm1jMWpWcmp3MzcwVG1MQ3hHYWtud3VjMDNqT0x6VGp4RFQtbEVEdWx0dU8wNHU4WlMyRDJ1NVFMNjd1Z2JuSUhn?oc=5) · yeeyi

方法：透明规则评分：A股动量、市场宽度、短线情绪、外围股市、A50先行、美元与人民币、VIX、美债10Y和新闻标题低权重语气；黄金与原油只作背景，事件传导链不直接计分。

> 这是可审计的通用市场研究提示，不是个性化仓位或买卖建议。

## 信号成绩单

![风险信号前向验证](charts/signal_scorecard.svg)

> 1 日方向命中率 **44.4%**，当前有效样本 **401** 条。

方法：开盘/午间信号验证当日收盘，收盘/夜间信号验证下一交易日；同时持续结算 3 日和 5 日复合收益。

> 样本不足时不输出稳定性结论，历史表现也不代表未来收益。

## 走势

![近一年 A 股涨跌日历](charts/market_calendar.svg)

![上证指数](charts/sh000001.svg)

![创业板指](charts/sz399006.svg)

## 最近 10 个交易日

| 日期 | 上证 | 深成 | 创业板 | 沪深300 | 科创50 | 成交额(亿) | 涨/跌/平 | 涨停 | 跌停 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-12-21 | 3624.26<br>+0.12% | 10833.03<br>+1.03% | 2365.32<br>+1.15% | 3987.46<br>-0.08% | 1329.98<br>-1.04% | 13599 | 4756/798/98 | 86 | 10 |
| 2026-12-18 | 3619.74<br>+0.10% | 10722.55<br>-0.84% | 2338.39<br>-1.19% | 3990.70<br>-0.05% | 1343.90<br>+0.28% | 13466 | 1653/3763/239 | 50 | 12 |
| 2026-12-17 | 3616.04<br>-0.17% | 10813.23<br>+0.07% | 2366.47<br>+0.31% | 3992.54<br>-0.07% | 1340.12<br>-0.27% | 13514 | 2760/2643/251 | 48 | 8 |
| 2026-12-16 | 3627.85<br>+0.01% | 10822.70<br>+0.47% | 2360.24<br>+1.33% | 4000.82<br>+0.24% | 1343.63<br>-0.01% | 11542 | 1629/3858/166 | 27 | 20 |
| 2026-12-15 | 3627.56<br>-0.14% | 10771.87<br>+0.21% | 2329.16<br>+0.28% | 3991.33<br>-0.17% | 1343.80<br>+0.80% | 13516 | 2161/3306/188 | 40 | 31 |
| 2026-12-14 | 3630.10<br>+0.03% | 10761.06<br>+0.72% | 2324.44<br>+0.32% | 3999.61<br>+0.25% | 1332.27<br>-1.16% | 9913 | 3486/1933/236 | 45 | 4 |
| 2026-12-11 | 3625.59<br>-0.74% | 10669.33<br>-1.17% | 2310.97<br>-1.21% | 3990.78<br>-0.65% | 1348.58<br>-2.78% | 12997 | 2512/2967/177 | 50 | 6 |
| 2026-12-10 | 3668.63<br>+0.92% | 10895.85<br>+2.14% | 2375.94<br>+3.11% | 4043.23<br>+1.19% | 1435.27<br>+3.93% | 10396 | 5070/476/111 | 56 | 1 |
| 2026-12-09 | 3635.07<br>-0.12% | 10667.45<br>-0.94% | 2304.29<br>-1.35% | 3995.85<br>-0.45% | 1381.00<br>+1.09% | 14218 | 1040/4509/108 | 53 | 7 |
| 2026-12-08 | 3606.37<br>+0.16% | 10647.59<br>+0.46% | 2304.77<br>+0.16% | 3991.42<br>-0.07% | 1341.11<br>+0.96% | 5840 | 4728/800/128 | 43 | 8 |

完整历史在 [data/](data/) 目录，共 707 个交易日。

## 市场情绪

最新交易日 2026-12-21：

- 涨停 **86** 家，跌停 **10** 家
- 炸板 31 家，炸板率 **26.5%**（越高说明封板越不牢）
- 最高 **10** 连板，2 板及以上共 13 家

| 日期 | 涨停 | 跌停 | 炸板 | 炸板率 | 最高连板 | 连板家数 |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-12-21 | 86 | 10 | 31 | 26.5% | 10 | 13 |
| 2026-12-18 | 50 | 12 | 17 | 25.4% | 13 | 19 |
| 2026-12-17 | 48 | 8 | 27 | 36.0% | 14 | 11 |
| 2026-12-16 | 27 | 20 | 23 | 46.0% | 6 | 8 |
| 2026-12-15 | 40 | 31 | 28 | 41.2% | 6 | 10 |
| 2026-12-14 | 45 | 4 | 37 | 45.1% | 9 | 18 |
| 2026-12-11 | 50 | 6 | 15 | 23.1% | 22 | 19 |
| 2026-12-10 | 56 | 1 | 22 | 28.2% | 8 | 19 |
| 2026-12-09 | 53 | 7 | 21 | 28.4% | 20 | 24 |
| 2026-12-08 | 43 | 8 | 11 | 20.4% | 12 | 16 |

## 行业板块

2026-12-21 领涨与领跌各五个：

| | 行业 | 涨跌幅 | 主力净流入(亿) | 领涨股 |
| --- | --- | --- | --- | --- |
| 领涨 | 横向通用软件 | +10.06% | 33.19 | 吉大正元 |
|  | 软件开发 | +6.87% | 51.60 | 吉大正元 |
|  | 视频媒体 | +6.68% | 1.55 | 芒果超媒 |
|  | 影视动漫制作 | +6.21% | 3.90 | 上海电影 |
|  | 医疗研发外包 | +6.11% | 8.34 | 皓元医药 |
| 领跌 | 综合电商 | -4.84% | -0.39 | 国联股份 |
|  | 火电设备 | -2.97% | -0.12 | 西子洁能 |
|  | 涂料 | -2.51% | -0.02 | 三棵树 |
|  | 黄金 | -2.23% | -13.41 | 晓程科技 |
|  | 贵金属 | -2.00% | -13.96 | 湖南白银 |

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
