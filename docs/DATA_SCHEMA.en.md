# Data Schema

[简体中文](DATA_SCHEMA.md) · English

The repository exposes CSV files for spreadsheet and research workflows, plus
JSON files for programmatic consumers. Monetary values use CNY 100 million
unless noted otherwise. Percentage fields are percentage points: `1.25` means
`1.25%`, not `0.0125`. A missing value means the field was unavailable from the
historical or live source; it must not be interpreted as zero.

## `data/YYYY.csv`

One row per trading session, sorted by date. A row is written only when the quote's
own timestamp is at or after 15:00 on that session; intraday values never enter this
file. Re-running a session verifies it: new values replace old ones, and fields that
could not be fetched keep their previous value.

| Field | Type | Meaning |
| --- | --- | --- |
| `date` | `YYYY-MM-DD` | Trading date |
| `*_close` | number | Close for each of the five tracked A-share indices |
| `*_pct` | number | Daily percentage change for each index |
| `amount_yi` | number | Combined Shanghai and Shenzhen turnover, in CNY 100 million |
| `up/down/flat` | integer | Advancing, declining, and unchanged listings across Shanghai, Shenzhen, and Beijing |
| `limit_up/limit_down` | integer | Limit-up and limit-down counts |
| `broken` | integer | Failed limit-up attempts |
| `broken_rate` | number | `broken / (limit_up + broken) × 100` |
| `max_streak` | integer | Highest consecutive limit-up streak (upstream `lbc`, not the "N days M boards" span) |
| `streak_2plus` | integer | Listings with a streak of at least two sessions |

Limit-up, failed, and limit-down counts exclude ST names. Breadth only exists at the
moment of publication: a missed session stays blank. Known mistakes and how they were
fixed are listed in the [correction log](CORRECTIONS.md) (Chinese).

## `data/pulses/YYYY-MM.csv`

Intraday observations. These files prepend two fields to the daily columns:

| Field | Meaning |
| --- | --- |
| `captured_at` | Beijing time as `YYYY-MM-DD HH:MM` |
| `slot` | `overnight`, `open`, `midday`, `close`, or `night`, decided by the real clock, not by which timer fired |

One more column follows the daily fields:

| `source` | Meaning |
| --- | --- |
| `live` | Captured during the session: indices, turnover, breadth; limit-up/down and streak fields are blank |
| `final` | Captured after the close, so the values are that session's close; only the latest one per slot is kept |
| `minute` | The 10:05 and 11:30 points read from the minute line after the close: indices and turnover only |

Use `live` and `minute` for intraday research. `final` rows are not intraday observations.

## `data/coverage.csv`

One row per session. `daily_at`, `pools_at`, `prev_zt_at`, `lhb_at`, `seats_at`, and `m5_at`
hold the Beijing time at which that item was completely captured (daily row, limit-up and
related lists, next-day outcomes, dragon-tiger board, its brokerage seats, 5-minute bars of
streak stocks). A blank means missing or partial, and `scripts/repair.py` retries it on the
next run. `minute_symbols`, `minute_em`, and `minute_qq` count the symbols in the full-market
minute package and their providers; `changes_rows` and `ticks_symbols` count anomaly events
and tick symbols. `note` explains what cannot be recovered.

## `data/archive/`

| Path | Content |
| --- | --- |
| `pools/YYYY-MM-DD_{zt,zb,dt,qs}.csv` | Limit-up, failed limit-up, limit-down, and strong-stock lists |
| `prev_zt/YYYY-MM-DD.csv` | How the previous session's limit-up stocks traded on this day |
| `daily_regime.csv` | Promotion rates, broken streaks, and large losses derived from the two above |
| `lhb/`, `lhb_seats/` | Dragon-tiger board stocks and brokerage seats |
| `intraday_5m/` | 5-minute bars of streak stocks and two indices; `source` is `em` or `sina` |
| `auction/` | **Mislabelled**: not auction data. See the note in that folder |

## Releases `fenshi-YYYY-MM`

| File | Content |
| --- | --- |
| `fenshi_all_DATE.csv.gz` | One-minute bars for about 5,200 Shanghai and Shenzhen stocks and 6 indices; East Money rows include 09:15–09:25 indicative prices |
| `changes_all_DATE.csv.gz` | Full-market anomaly events, second resolution |
| `ticks_core_DATE.csv.gz` | Ticks of the 100–150 most active names, including the call auction |
| `*.manifest.json` | Row counts, providers, gaps, and checksums |

Minute columns are `code,time,open,price,high,low,vol,amount,avg_price`: `price` is the close of
the minute, `vol` is in lots of 100 shares, `amount` is in CNY, and `avg_price` is the running
session average.

`qq_fallback_codes` lists the stocks taken from Tencent instead (older manifests lack the field:
any stock without 09:15–09:24 rows). They have no auction minutes; open, high, and low equal the
close of each minute; 15:01–15:30 rows carry after-hours fixed-price trading; and `vol` of STAR
Market stocks is converted from shares, so it may have decimals. In the packages of 11-30 through
12-28 that `vol` was still in shares (100 times too large): read them with `scripts/fenshi_reader.py`.

## `data/sectors.csv`

Stores the five leading and five trailing industries for each valid trading
date. `rank_type` is `up` or `down`; `net_inflow_yi` is estimated main-fund net
inflow in CNY 100 million.

## `data/latest.json`

The stable aggregate entry point for the latest daily row, most recent pulse,
sector rankings, analysis, global context, scorecard, and job status. Consumers
should check the top-level `schema_version`; the current version is `1`.

## `data/global.json`

The latest cross-market snapshot covers the S&P 500, Nasdaq, Dow, Nikkei 225,
Hang Seng, a European equity ETF proxy, VIX, and the US 10-year Treasury yield
(Sina first; CBOE, the US Treasury, and FRED as fallbacks; `source` names the one used
and `date` is the quote date). `cross_assets` adds FTSE China A50 futures, USD/CNH,
DXY, COMEX gold, and WTI crude.

A50, USD/CNH, and DXY are bounded scoring evidence. Gold and WTI remain context
only and never add or subtract points directly. Market records include `close`,
`pct`, `previous_close`, and the upstream quote time. Proxy instruments are
identified through `kind` and `region`.

`health` reports each source as `fresh`, `partial`, `stale`, or `missing`. When
an upstream request fails, the pipeline may retain the last good observation
and marks the record with `stale: true` rather than presenting it as current.
Anything older than five days is stale; stale values are shown but never scored.

## `data/analysis.json`

A transparent rules engine produces a cross-market risk temperature from
`-100` to `+100`. Components include A-share momentum, breadth, limit-up/down
sentiment, global equity performance, A50, USD/CNH and DXY, VIX, US 10Y, and a
bounded low-weight headline tone signal.

- `signals` preserves every score contribution and its explanation.
- `advice` contains general research observations, never personalized trade or
  allocation instructions.
- `news` contains deterministically deduplicated headline clues.
- `events` groups clues into central banks and rates, inflation and employment,
  geopolitics and trade, technology and industry, commodities and costs,
  dollar and renminbi, and domestic policy and demand.

Each event cluster contains `macro_path`, `a_share_lens`, `watch`,
`invalidation`, and up to two example headlines. `watch.state` is `fresh`,
`stale`, or `missing`. One headline may match several transmission channels.
Cluster counts are clue counts, not confirmed events, and event chains do not
directly alter the risk score.

## `data/signals/YYYY.csv`

An append-only ledger of the evidence visible at each automated run. It records
the slot, score, `confidence` (how complete the inputs were, not how accurate the signal is), Shanghai Composite reference, average global move,
A50 change, USD/CNH, DXY, VIX, US 10Y, and degraded source names. Rows are unique
and sorted by `captured_at`. The ledger stores real run-time observations only;
it does not backfill signals with information that became available later.

## `data/scorecard.json`

Forward-only validation for recorded signals. Each session uses exactly one signal:
the last one recorded after the previous close and before 09:15, settled against that
session's Shanghai Composite return (`for_date`). Signals recorded during or after the
session do not count as forecasts. Three- and five-session compound returns are settled
as well.

`status` remains `collecting` until at least 20 directional one-session samples
have matured. Until then, consumers must not present a stable hit rate or
calibration claim. `verdict` states in one sentence whether the score predicts anything.

## `data/status.json`

Refreshed on every workflow run. `planned_at` and `delay_minutes` record the scheduled time
and how late the job started; `market_data_time` is the quote's own timestamp.
`market_state` can be:

- `live`: an intraday pulse was updated;
- `closed`: the official daily row was updated;
- `non_trading`: the market is closed, quotes were just reset before the open, or their
  timestamp is wrong; nothing was written;
- `unavailable`: the source is unavailable and the last valid market data is
  preserved;
- `checking`: the workflow is still evaluating the current slot.

## Compatibility rules

- Historical rows may omit sentiment columns introduced later. Treat them as
  `null`, not zero.
- New CSV fields are appended to the end of a row.
- Breaking JSON changes increment `schema_version`.
- Always inspect freshness before comparing or displaying live observations.
