# 数据字典

[English](DATA_SCHEMA.en.md) · 简体中文

仓库同时提供适合表格分析的 CSV 和适合程序消费的 JSON。金额统一使用亿元，
涨跌幅和炸板率使用百分数值（例如 `1.25` 表示 `1.25%`）。缺失值表示该字段在
历史回填时不可得，不代表数值为零。

## `data/YYYY.csv`

每个交易日一行，日期升序。只有行情自带的时间停在这一天 15:00 以后，才会写这一行；
盘中的数绝不写进来。同一天再次运行是复核：新取到的盖旧的，这次没取到的保留原值。

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `date` | `YYYY-MM-DD` | 交易日 |
| `*_close` | number | 五大指数收盘点位 |
| `*_pct` | number | 五大指数当日涨跌幅（%） |
| `amount_yi` | number | 沪深两市成交额（亿元） |
| `up/down/flat` | integer | 沪深北上涨/下跌/平盘家数 |
| `limit_up/limit_down` | integer | 涨停/跌停家数 |
| `broken` | integer | 炸板家数 |
| `broken_rate` | number | `炸板 / (涨停 + 炸板) × 100` |
| `max_streak` | integer | 当日最高连续涨停板数（东财 `lbc`，不是“几天几板”里的天数） |
| `streak_2plus` | integer | 连续涨停 2 板及以上的股票数 |

涨停、炸板、跌停三个家数都来自东财股池，不含 ST。涨跌平家数只有“此刻”的值，
过后没有接口能查，错过了就空着。已经改过的错误见 [更正记录](CORRECTIONS.md)。

## `data/pulses/YYYY-MM.csv`

盘中观察表。在日线字段前增加：

| 字段 | 说明 |
| --- | --- |
| `captured_at` | 北京时间 `YYYY-MM-DD HH:MM` |
| `slot` | `overnight`、`open`、`midday`、`close` 或 `night`，由真实时刻决定，不看是哪个定时器 |

日线字段之后还有一列 `source`：

| `source` | 含义 |
| --- | --- |
| `live` | 盘中当场取的：指数、成交额、涨跌家数；涨跌停和连板留空 |
| `final` | 收盘以后取的，数值就是当天收盘值；每个交易日每个时段只留最近一条 |
| `minute` | 收盘后从分钟线里读的 10:05 和 11:30 两个时刻，只有指数和成交额 |

研究盘中演化时用 `live` 和 `minute`；`final` 不是盘中观察。

## `data/coverage.csv`

对账表，每个交易日一行。`daily_at`、`pools_at`、`prev_zt_at`、`lhb_at`、`seats_at`、
`m5_at` 是这一项取全的北京时间（日线与情绪、涨停炸板跌停强势池、昨日涨停今日表现、
龙虎榜、龙虎榜席位、连板股 5 分钟线），空着就是缺或只取到一部分，`scripts/repair.py`
下一次运行会补。`minute_symbols`、`minute_em`、`minute_qq` 是全市场 1 分钟线录到的标的数
和各来源的只数，`changes_rows`、`ticks_symbols` 是盘口异动条数和逐笔标的数，
`note` 写补不回来的原因。

## `data/archive/`

| 路径 | 内容 |
| --- | --- |
| `pools/YYYY-MM-DD_{zt,zb,dt,qs}.csv` | 涨停、炸板、跌停、强势股名单 |
| `prev_zt/YYYY-MM-DD.csv` | 上一交易日的涨停股，这一天的开高低收 |
| `daily_regime.csv` | 由上面两样算出的晋级率、断板、大面等 |
| `lhb/`、`lhb_seats/` | 龙虎榜上榜股票、营业部席位 |
| `intraday_5m/` | 连板股和两只指数的 5 分钟线；`source` 是 `em`（东财）或 `sina`（新浪，备用） |
| `auction/` | **名不副实**：不是竞价数据，已停写，见该目录的说明 |

## Releases `fenshi-YYYY-MM`

每个交易日一组文件，不占 Git 历史：

| 文件 | 内容 |
| --- | --- |
| `fenshi_all_日期.csv.gz` | 沪深约 5,200 只股票和 6 只指数的 1 分钟线；东财来源的含 9:15—9:25 虚拟撮合价 |
| `changes_all_日期.csv.gz` | 全市场盘口异动，精确到秒（封板、开板、大单、火箭发射等 22 种） |
| `ticks_core_日期.csv.gz` | 当天最活跃约 100—150 只的逐笔，含竞价 |
| `*.manifest.json` | 条数、来源、缺了哪些、校验和 |

1 分钟线各列：`code,time,open,price,high,low,vol,amount,avg_price`。`price` 是这一分钟的收盘价，
`vol` 单位是手，`amount` 是元，`avg_price` 是当天到此刻的均价。

清单里的 `qq_fallback_codes` 是改用腾讯分时的股票（更早的清单没有这一项，凡是没有 9:15—9:24 行的就是）：
没有竞价；每分钟的开高低都等于收；多出 15:01—15:30 的盘后分钟，创业板、科创板的盘后定价成交记在里面；
科创板的 `vol` 由股换算，会带小数。11-30—12-28 的包里这部分 `vol` 记的是股（大 100 倍），
读的时候用 `scripts/fenshi_reader.py`，见 [`CORRECTIONS.md`](CORRECTIONS.md)。

## `data/sectors.csv`

每个有效交易日保存行业领涨和领跌各 5 行。`rank_type` 为 `up` 或 `down`，
`net_inflow_yi` 为主力净流入亿元数。

## `data/latest.json`

聚合最新日线、最近一次 pulse、行业排行和任务状态。顶层包含
`schema_version`；消费者应先检查该值，目前版本为 `1`。

## `data/global.json`

最近的跨市场快照：标普 500、纳斯达克、道琼斯、日经 225、恒生指数和欧洲
股票 ETF 代理，以及 VIX 与美国 10 年期国债收益率（新浪；备用 CBOE、美国财政部、FRED，
`source` 写明用了哪个，`date` 是报价日期）。`cross_assets`
另外记录富时中国 A50 期货、美元兑离岸人民币、美元指数、COMEX 黄金和 WTI
原油；前三者是有上限的评分证据，黄金与原油只作背景，不直接加减分。每个市场记录
`close`、`pct`、`previous_close` 和源端报价时间；代理品种会在 `kind` 和
`region` 中明确标注。`health` 记录各数据源是 `fresh`、`partial`、`stale`
还是 `missing`；上游临时失败时保留最近有效值，并通过 `stale` 显式标记。
报价日期超过 5 天的一律算陈旧；陈旧的数只展示，不参与评分。

## `data/analysis.json`

透明规则生成的跨市场风险温度，范围 `-100` 到 `+100`。组成项包括 A 股动量、
市场宽度、涨跌停情绪、外围市场均值、A50 先行、美元与人民币、VIX、美债 10Y
和低权重新闻标题语气。
`signals` 保留每项贡献，`advice` 是通用研究观察，不是个性化买卖指令。
`news` 是确定性去重后的标题线索；`events` 按央行利率、通胀就业、地缘贸易、
科技产业、商品成本、美元人民币和国内政策需求分类。每个事件簇包含
`macro_path`、`a_share_lens`、`watch`、`invalidation` 和最多两条标题例证。
`watch.state` 为 `fresh`、`stale` 或 `missing`。同一标题可以命中多个传导渠道；
分类数量不是已确认事件，事件链也不直接改变风险评分。

## `data/signals/YYYY.csv`

每次自动任务保存一条当时可见的风险信号，包括时段、评分、数据齐全度（`confidence`，高/中/低，说的是数取得齐不齐，不是准不准）、上证参考点、
外围均值、A50 涨跌幅、USD/CNH、美元指数、VIX、美债 10Y 和数据健康状态。记录按 `captured_at` 唯一且升序，
只保存真实运行结果，不使用事后信息回填信号。

## `data/scorecard.json`

信号的前向验证成绩单。每个交易日只取一条：上一交易日收盘后、当天 9:15 以前最后记下的
那条，和当天上证涨跌对答案（`for_date`）；盘中和收盘后才记下的不算预测。同时结算 3 日、
5 日复合收益。方向性样本未达到 20 条时状态为 `collecting`；`verdict` 用一句话说明
这个分数到底有没有预测力。

## `data/status.json`

每次 Action 都会刷新。`planned_at` 和 `delay_minutes` 是计划时刻和迟到分钟数，
`market_data_time` 是行情自带的时间。`market_state` 可能为：

- `live`：盘中 pulse 已更新；
- `closed`：正式日线已更新；
- `non_trading`：休市、开盘前行情刚清零，或行情时间不对，本次什么都没写；
- `unavailable`：数据源暂不可用，仓库保留上一份有效行情；
- `checking`：任务仍在检查中。

## 兼容性

历史年表可能缺少后来加入的情绪列，读取端应把缺失字段当作 `null`。新增字段
只追加在 CSV 尾部；JSON 的破坏性结构变化会提升 `schema_version`。
