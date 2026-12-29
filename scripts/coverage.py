#!/usr/bin/env python3
"""每个交易日记全了没有：一张对账表 data/coverage.csv。

每一格写的是“这一项最后一次在收盘后取全的北京时间”。空着就是缺，或者只取到半截。
repair.py 只看这张表决定补什么，所以漏跑、迟到、某个接口临时失败，下一次运行会自己补上。
"""

import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import snapshot  # noqa: E402

COVERAGE_CSV = "coverage.csv"
# 前六项由每日任务填；后五项来自全市场分钟录制器的清单
TIME_ITEMS = ["daily", "pools", "prev_zt", "lhb", "seats", "m5"]
COVERAGE_HEADER = (
    ["date"]
    + [f"{name}_at" for name in TIME_ITEMS]
    + ["minute_symbols", "minute_em", "minute_qq", "changes_rows", "ticks_symbols", "note"]
)
LABELS = {
    "daily": "日线与情绪",
    "pools": "涨停/炸板/跌停/强势池",
    "prev_zt": "昨日涨停今日表现",
    "lhb": "龙虎榜",
    "seats": "龙虎榜席位",
    "m5": "连板股 5 分钟线",
    "minute_symbols": "全市场 1 分钟",
    "changes_rows": "全市场盘口异动",
}
MINUTE_FULL = 4500


def path():
    return snapshot.DATA_DIR / COVERAGE_CSV


def load():
    """{日期: 行}。没有这张表时返回空字典。"""
    if not path().exists():
        return {}
    with path().open(encoding="utf-8") as f:
        return {row["date"]: row for row in csv.DictReader(f)}


def save(table):
    rows = [
        {name: table[date].get(name, "") or "" for name in COVERAGE_HEADER}
        for date in sorted(table)
    ]
    path().parent.mkdir(parents=True, exist_ok=True)
    with path().open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=COVERAGE_HEADER, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    return path()


def ensure(table, date):
    return table.setdefault(date, {**{name: "" for name in COVERAGE_HEADER}, "date": date})


def mark(date, item, stamp):
    """记下某一项在 stamp 取全了；stamp 给空串就是标成“要重取”。"""
    table = load()
    ensure(table, date)[f"{item}_at"] = stamp
    save(table)


def missing(table, date):
    """这一天还缺哪几项（按该补的先后顺序）。"""
    row = table.get(date) or {}
    return [name for name in TIME_ITEMS if not row.get(f"{name}_at")]


def summary(days=10):
    """最近若干个交易日每一项记全了几天，给 README 和网页用。"""
    table = load()
    recent = [table[date] for date in sorted(table)[-days:]]
    if not recent:
        return []
    out = []
    for name, label in LABELS.items():
        if name == "minute_symbols":
            done = [r for r in recent if int(r.get(name) or 0) >= MINUTE_FULL]
        elif name == "changes_rows":
            done = [r for r in recent if int(r.get(name) or 0) > 0]
        else:
            done = [r for r in recent if r.get(f"{name}_at")]
        gaps = [r["date"] for r in recent if r not in done]
        out.append({
            "key": name, "label": label,
            "done": len(done), "days": len(recent), "missing": gaps,
        })
    return out
