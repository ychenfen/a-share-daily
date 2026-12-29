#!/usr/bin/env python3
"""自查自补：对着 data/coverage.csv，把最近 14 个交易日里缺的东西补上。

定时任务会迟到、会漏跑，接口也会临时失败。这些都不用人管：
下一次运行看到哪天哪一项没有“取全”的时间，就去补哪一项，补全了才记下时间。

- 日表：和官方日线逐日核对，收盘点位差 0.02 以上就改过来；
- 涨停、炸板、跌停、强势股名单：东财只留 14 个交易日，所以先补这一项、从最老的补起；
- 涨停名单取到以后再和同花顺核对，差几只写进对账表的备注。差 3 只以上先不算取全，
  下次再取一遍；两次差得一模一样就是口径不同，照记放行，不让它卡住后面的内容；
- 刚收盘那几分钟取到的先存下，15:30 以后再取一次才算全；龙虎榜要等到晚上九点以后；
- 开盘 10:05 和午间 11:30 的点位：收盘后从分钟线里读，定时器迟到也不影响。

涨跌家数只有“此刻”的值，过后没有接口能查，缺了就空着，不拿口径不同的数去填。
"""

import argparse
import csv
import json
import os
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coverage  # noqa: E402
import market_clock  # noqa: E402
import record_archive as archive  # noqa: E402
import snapshot  # noqa: E402

WINDOW = 14
BUDGET_SECONDS = 420
CLOSE_TOLERANCE = 0.02
MAX_POOL_GAP = 3
PULSE_TIMES = (("10:05", "open"), ("11:30", "midday"))
REPOSITORY = os.environ.get("GITHUB_REPOSITORY") or "ychenfen/a-share-daily"


def compact(day):
    return day.replace("-", "")


def dashed(digits):
    return f"{digits[:4]}-{digits[4:6]}-{digits[6:8]}"


# ---------------------------------------------------------------- 官方日线

def parse_em_index(payload):
    out = {}
    previous = None
    for line in (payload.get("data") or {}).get("klines") or []:
        day, close, amount = line.split(",")[:3]
        close = float(close)
        out[day] = {
            "close": close,
            "pct": (close / previous - 1) * 100 if previous else None,
            "amount_yi": float(amount) / 1e8,
        }
        previous = close
    return out


def parse_sina_index(payload):
    out = {}
    previous = None
    for bar in payload or []:
        close = round(float(bar["close"]), 2)
        out[bar["day"]] = {
            "close": close,
            "pct": (close / previous - 1) * 100 if previous else None,
            "amount_yi": None,
        }
        previous = close
    return out


def parse_sohu_index(payload):
    out = {}
    for line in (payload[0].get("hq") if payload else None) or []:
        day, _, close, _, pct = line[:5]
        out[day] = {
            "close": float(close),
            "pct": float(pct.rstrip("%")),
            "amount_yi": float(line[8]) / 1e4,
        }
    return out


def fetch_index_history(code, days=WINDOW + 6):
    """{交易日: 收盘、涨跌幅、成交额}。东财、搜狐都带成交额；都不通就用新浪，只有点位。"""
    secid = f"{'1' if code.startswith('sh') else '0'}.{code[2:]}"
    today = datetime.now(snapshot.beijing_tz())
    start, end = (today - timedelta(days=2 * days)).strftime("%Y%m%d"), today.strftime("%Y%m%d")
    sources = (
        ("https://push2his.eastmoney.com/api/qt/stock/kline/get"
         f"?secid={secid}&fields1=f1,f2&fields2=f51,f53,f57&klt=101&fqt=0"
         f"&lmt={days}&end=20500101", parse_em_index),
        (f"https://q.stock.sohu.com/hisHq?code=zs_{code[2:]}&start={start}&end={end}"
         "&stat=0&order=A", parse_sohu_index),
        ("https://quotes.sina.cn/cn/api/json_v2.php/CN_MarketDataService.getKLineData"
         f"?symbol={code}&scale=240&ma=no&datalen={days}", parse_sina_index),
    )
    for url, parse in sources:
        try:
            history = parse(json.loads(archive.fast_fetch(url, min_interval=0.4)))
        except Exception as e:
            print(f"  [repair] {code} 日线失败: {e}", file=sys.stderr)
            continue
        if history:
            return history
    return {}


def finished_days(history, now):
    """已经收盘的交易日。今天要过了 15:05 才算。"""
    today = now.strftime("%Y-%m-%d")
    closed = now.strftime("%H:%M") >= "15:05"
    return sorted(day for day in history if day < today or (day == today and closed))


# ---------------------------------------------------------------- 涨停名单和第二来源核对

def ths_limit_ups(day):
    """同花顺这一天的涨停代码（沪深，不含北交所和 ST）。取不到或没取全返回 None。"""
    codes = set()
    for page in range(1, 6):
        url = (
            "https://data.10jqka.com.cn/dataapi/limit_up/limit_up_pool"
            f"?page={page}&limit=200&field=199112&filter=HS,GEM2STAR"
            f"&order_field=330324&order_type=0&date={compact(day)}"
        )
        try:
            data = json.loads(archive.fast_fetch(url, min_interval=1.0)).get("data") or {}
        except Exception as e:
            print(f"  [repair] {day} 同花顺涨停名单失败，这次不核对: {e}", file=sys.stderr)
            return None
        rows = data.get("info") or []
        codes.update(row["code"] for row in rows)
        total = int((data.get("page") or {}).get("total") or 0)
        if total and len(codes) >= total:
            return codes
        if not rows:
            break
    return None


def compare_pools(day):
    """返回 (差几只, 写进备注的话)。第二来源取不到就当作没有分歧。"""
    theirs = ths_limit_ups(day)
    if theirs is None:
        return 0, ""
    ours = {row["code"] for row in archive.read_pool(day, "zt") if archive.is_tracked(row)}
    extra, lacking = sorted(ours - theirs), sorted(theirs - ours)
    if not extra and not lacking:
        return 0, ""
    parts = [f"东财多 {'、'.join(extra[:5])}" if extra else "",
             f"同花顺多 {'、'.join(lacking[:5])}" if lacking else ""]
    count = len(extra) + len(lacking)
    return count, f"涨停名单和同花顺差 {count} 只（{'，'.join(p for p in parts if p)}）"


# ---------------------------------------------------------------- 日表

def pool_fields(day):
    """从归档名单重算涨停、炸板、跌停、连板。名单不齐返回空字典。"""
    pools = {kind: archive.read_pool(day, kind) for kind in ("zt", "zb", "dt")}
    if pools["zt"] is None or pools["zb"] is None or pools["dt"] is None:
        return {}
    zt, zb, dt = (len(pools[kind]) for kind in ("zt", "zb", "dt"))
    fields = {"limit_up": zt, "broken": zb, "limit_down": dt}
    fields["broken_rate"] = f"{100 * zb / (zt + zb):.1f}" if zt + zb else ""
    fields.update(snapshot.streak_fields(
        snapshot.streak_ladder(row["lbc"] for row in pools["zt"])
    ))
    return fields


def check_daily(day, histories, old, pools_complete):
    """和官方日线、归档名单核对这一天的日表。返回 (改好的行, 改了什么, 是否取全)。"""
    row = {name: (old or {}).get(name, "") for name in snapshot.CSV_HEADER}
    row["date"] = day
    changes = []

    def put(name, value):
        if str(value) != str(row.get(name, "")):
            changes.append(f"{name} {row.get(name) or '空'}→{value}")
            row[name] = value

    verified = True
    for code, name in snapshot.INDEXES:
        official = histories.get(code, {}).get(day)
        if not official:
            verified = False
            continue
        recorded = row.get(f"{name}_close")
        if not recorded or abs(float(recorded) - official["close"]) > CLOSE_TOLERANCE:
            put(f"{name}_close", f"{official['close']:.2f}")
            if official["pct"] is not None:
                put(f"{name}_pct", f"{official['pct']:.2f}")

    amounts = [
        (histories.get(code, {}).get(day) or {}).get("amount_yi")
        for code in ("sh000001", "sz399001")
    ]
    if all(amounts):
        total = sum(amounts)
        recorded = float(row.get("amount_yi") or 0)
        if abs(recorded - total) > 0.02 * total:
            put("amount_yi", f"{total:.1f}")

    if pools_complete:
        for name, value in pool_fields(day).items():
            put(name, value)
    return row, changes, verified and snapshot.daily_complete(row)


# ---------------------------------------------------------------- 全市场分钟包的清单

def fetch_manifest(day, prefix):
    """分钟录制器发布在 Release 里的清单；还没录或取不到返回空字典。"""
    url = (
        f"https://github.com/{REPOSITORY}/releases/download/"
        f"fenshi-{day[:7]}/{prefix}_{day}.manifest.json"
    )
    try:
        return json.loads(archive.fast_fetch(url, min_interval=0.3))
    except Exception:
        return {}


def note_packages(day, table):
    """把分钟包、盘口异动、逐笔的条数抄进对账表。"""
    row = coverage.ensure(table, day)
    if not row.get("minute_symbols"):
        minute = fetch_manifest(day, "fenshi_all")
        row["minute_symbols"] = minute.get("recorded_symbols", "")
        row["minute_em"] = minute.get("em_ok", "")
        row["minute_qq"] = minute.get("qq_fallback_ok", "")
    if not row.get("changes_rows"):
        fine = fetch_manifest(day, "fine")
        row["changes_rows"] = (fine.get("changes") or {}).get("rows", "")
        row["ticks_symbols"] = (fine.get("ticks_core") or {}).get("recorded_symbols", "")


# ---------------------------------------------------------------- 开盘、午间的点位

def fetch_index_minutes(code):
    """腾讯近 5 日分时：{交易日: {"prec": 昨收, "HH:MM": (价, 累计成交额亿)}}。"""
    url = f"https://web.ifzq.gtimg.cn/appstock/app/day/query?code={code}"
    payload = json.loads(archive.fast_fetch(url, min_interval=0.5))
    out = {}
    for entry in (payload.get("data") or {}).get(code, {}).get("data") or []:
        points = {}
        for line in entry.get("data") or []:
            parts = line.split()
            if len(parts) >= 4:
                points[f"{parts[0][:2]}:{parts[0][2:]}"] = (float(parts[1]), float(parts[3]) / 1e8)
        if points and entry.get("prec"):
            out[dashed(str(entry["date"]))] = {"prec": float(entry["prec"]), **points}
    return out


def minute_pulse(day, clock, minutes):
    """某天某一刻的五大指数和两市累计成交额；缺一个指数就不写。"""
    quotes = {}
    for code, _ in snapshot.INDEXES:
        series = minutes.get(code, {}).get(day) or {}
        if clock not in series or "15:00" not in series:
            return None
        price, amount = series[clock]
        quotes[code] = {
            "close": price,
            "pct": (price / series["prec"] - 1) * 100,
            "amount_yi": amount,
        }
    return snapshot.index_fields(day, quotes)


def recorded_moments():
    """已经有记录的时刻，形如 “2026-12-28 10:05”。"""
    seen = set()
    pulse_dir = snapshot.DATA_DIR / "pulses"
    for path in sorted(pulse_dir.glob("*.csv")) if pulse_dir.exists() else []:
        with path.open(encoding="utf-8") as f:
            seen.update(row["captured_at"] for row in csv.DictReader(f))
    return seen


def fill_minute_pulses(days):
    """收盘后补上 10:05 和 11:30 两个观察点；那一分钟已经当场记过的不动。"""
    seen = recorded_moments()
    wanted = [
        (day, clock, slot) for day in days for clock, slot in PULSE_TIMES
        if f"{day} {clock}" not in seen
    ]
    if not wanted:
        return 0
    try:
        minutes = {code: fetch_index_minutes(code) for code, _ in snapshot.INDEXES}
    except Exception as e:
        print(f"  [repair] 指数分时失败，开盘和午间点位下次再补: {e}", file=sys.stderr)
        return 0
    written = 0
    for day, clock, slot in wanted:
        row = minute_pulse(day, clock, minutes)
        if row:
            snapshot.append_pulse(row, f"{day} {clock}", slot, "minute")
            written += 1
    return written


# ---------------------------------------------------------------- 主流程

# 每一项最早几点取到的才算数（当天的小时数）。隔天再取自然都满足。
SETTLED_AT = {"pools": 15.5, "prev_zt": 15.5, "m5": 15.5, "daily": 15.5, "lhb": 21, "seats": 21}


def is_settled(day, item, now):
    return now >= datetime.strptime(day, "%Y-%m-%d") + timedelta(hours=SETTLED_AT[item])


def run(now, only=None, budget=BUDGET_SECONDS):
    stamp = now.strftime("%Y-%m-%d %H:%M")
    deadline = time.monotonic() + budget
    in_time = lambda: time.monotonic() < deadline  # noqa: E731
    table = coverage.load()

    days = WINDOW + 6
    if only:
        days = max(days, (now - datetime.strptime(only, "%Y-%m-%d")).days + 5)
    base = fetch_index_history("sh000001", days)
    calendar = finished_days(base, now)
    if not calendar:
        print("[repair] 取不到官方日线，这次不补")
        return 0
    window = [only] if only else calendar[-WINDOW:]
    previous = {day: calendar[i - 1] if i else None for i, day in enumerate(calendar)}
    todo = {day: coverage.missing(table, day) for day in window}
    if only and not todo[only]:
        todo[only] = list(coverage.TIME_ITEMS)
    rows = {row["date"]: row for row in snapshot.load_daily_rows()}
    report = []

    def done(day, item, ok):
        if ok and is_settled(day, item, now):
            coverage.ensure(table, day)[f"{item}_at"] = stamp
            report.append(f"{day} {coverage.LABELS[item]}")

    # 名单会过期，最先补，从最老的补起
    for day in window:
        if "pools" in todo[day] and in_time():
            old = rows.get(day) or {}
            expected = {"zb": int(old.get("broken") or 0), "dt": int(old.get("limit_down") or 0)}
            ok = archive.record_pools(day, expected)
            if ok and is_settled(day, "pools", now):
                gap, note = compare_pools(day)
                entry = coverage.ensure(table, day)
                ok = gap <= MAX_POOL_GAP or note == entry["note"]
                entry["note"] = note
                if note:
                    print(f"  [repair] {day} {note}")
            done(day, "pools", ok)

    for day in window:
        coverage.ensure(table, day)
        if in_time():
            note_packages(day, table)

    daily_todo = [day for day in window if "daily" in todo[day] or "pools" in todo[day]]
    if daily_todo:
        histories = {"sh000001": base}
        for code, _ in snapshot.INDEXES[1:]:
            histories[code] = fetch_index_history(code, days)
        for day in daily_todo:
            row, changes, complete = check_daily(
                day, histories, rows.get(day), bool(table[day].get("pools_at"))
            )
            if changes or day not in rows:
                snapshot.append_row(row)
                print(f"  [repair] {day} 日表: {'；'.join(changes)}")
            done(day, "daily", complete)

    for day in window:
        if "prev_zt" in todo[day] and table[day].get("pools_at") and in_time():
            before = previous.get(day)
            # 前一天的名单也得是全的，不然“昨日涨停”少一截
            if not (table.get(before) or {}).get("pools_at"):
                continue
            done(day, "prev_zt", archive.record_prev_zt(
                day, prev_day=before, use_live_quotes=day == calendar[-1]))
        if "lhb" in todo[day] and in_time():
            done(day, "lhb", archive.record_lhb(day))
        if "seats" in todo[day] and in_time():
            done(day, "seats", archive.record_lhb_seats(day))
        if "m5" in todo[day] and table[day].get("pools_at") and in_time():
            done(day, "m5", archive.record_m5(day))

    pulses = fill_minute_pulses(window[-5:])
    coverage.save(table)

    left = [
        f"{day} 缺{'、'.join(coverage.LABELS[item] for item in items)}"
        for day in window if (items := coverage.missing(table, day))
    ]
    print(f"[repair] 补全 {len(report)} 项，开盘和午间点位 {pulses} 条" + ("：" if report else ""))
    for line in report:
        print(f"  + {line}")
    for line in left:
        print(f"  - 还{line}")
    return 0


def main():
    parser = argparse.ArgumentParser(description="自查自补最近 14 个交易日的记录")
    parser.add_argument(
        "--date", default="",
        help="只看这一天 YYYY-MM-DD：缺什么补什么，什么都不缺就整天重取（留空=查最近 14 个交易日）",
    )
    parser.add_argument("--budget", type=int, default=BUDGET_SECONDS, help="最多花多少秒")
    args = parser.parse_args()
    now = market_clock.naive(datetime.now(snapshot.beijing_tz()))
    return run(now, only=args.date or None, budget=args.budget)


if __name__ == "__main__":
    sys.exit(main())
