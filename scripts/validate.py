#!/usr/bin/env python3
"""Validate repository data before an automated commit is pushed.

两类结果：文件坏了（表头、日期、JSON）算失败，不提交；数对不上（盘中值当成收盘、
日表和名单不一致、名单有重复）只报警告，照样提交——拦下来会把当天别的数据一起丢掉，
repair.py 下一次运行会去补。
"""

import csv
import json
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coverage  # noqa: E402
import record_archive  # noqa: E402
import repair  # noqa: E402
import snapshot  # noqa: E402
from snapshot import (  # noqa: E402
    CSV_HEADER,
    DATA_DIR,
    PULSE_HEADER,
    ROOT,
    SECTOR_CSV,
    SECTOR_HEADER,
    daily_csv_paths,
    load_daily_rows,
)


def valid_date(value):
    try:
        datetime.strptime(value, "%Y-%m-%d")
        return True
    except (TypeError, ValueError):
        return False


def pulse_warnings(daily):
    """盘中观察和收盘值有没有混在一起。"""
    out = []
    pulse_dir = snapshot.DATA_DIR / "pulses"
    for path in sorted(pulse_dir.glob("*.csv")) if pulse_dir.exists() else []:
        with path.open(encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        for row in rows:
            at, day, source = row["captured_at"], row["date"], row.get("source")
            live = at[:10] == day and "09:25" <= at[11:] < "15:00"
            if source not in ("live", "final", "minute"):
                out.append(f"{path.name} {at}: source 是 {source!r}")
            elif source != "final" and not live:
                out.append(f"{path.name} {at}: 标成盘中，时刻却不在 {day} 盘中")
            elif source == "final" and at < f"{day} 15:00":
                out.append(f"{path.name} {at}: 标成收盘值，但还没到 {day} 15:00")
            elif source == "final" and day in daily:
                for _, name in snapshot.INDEXES:
                    pulse, close = row.get(f"{name}_close"), daily[day].get(f"{name}_close")
                    if pulse and close and abs(float(pulse) - float(close)) > repair.CLOSE_TOLERANCE:
                        out.append(f"{path.name} {at}: {name} {pulse} 不是 {day} 的收盘 {close}")
    return out


def pool_warnings(daily):
    """名单有没有重复，日表的家数和名单对不对得上。"""
    out = []
    for path in sorted((record_archive.ARCHIVE_DIR / "pools").glob("*.csv")):
        with path.open(encoding="utf-8") as f:
            codes = [row["code"] for row in csv.DictReader(f)]
        if len(codes) != len(set(codes)):
            out.append(f"{path.name}: {len(codes) - len(set(codes))} 行重复")
    for day, row in daily.items():
        wrong = [
            f"{name} 日表 {row.get(name) or '空'} 名单 {value}"
            for name, value in repair.pool_fields(day).items()
            if str(row.get(name, "")) != str(value)
        ]
        if wrong:
            out.append(f"{day}: {'，'.join(wrong)}")
    return out


def coverage_errors():
    path = coverage.path()
    if not path.exists():
        return [f"缺少 {path}"]
    with path.open(encoding="utf-8") as f:
        reader = csv.DictReader(f)
        dates = [row["date"] for row in reader]
    out = []
    if reader.fieldnames != coverage.COVERAGE_HEADER:
        out.append(f"{path}: 表头与 COVERAGE_HEADER 不一致")
    if dates != sorted(set(dates)) or not all(valid_date(date) for date in dates):
        out.append(f"{path}: 日期必须合法、升序且唯一")
    return out


def main():
    errors = []
    checks = 0
    seen_dates = set()

    paths = daily_csv_paths()
    if not paths:
        errors.append("没有找到 data/YYYY.csv 行情年表")

    for path in paths:
        with path.open(encoding="utf-8") as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        checks += 1
        # 历史年表可能早于新情绪列；允许它是当前 schema 的有序前缀，
        # 新写入的年份仍由 snapshot/backfill 自动使用完整表头。
        expected = CSV_HEADER[: len(reader.fieldnames or [])]
        if reader.fieldnames != expected:
            errors.append(f"{path}: 表头不是当前 CSV_HEADER 的有序前缀")
        dates = [row.get("date") for row in rows]
        if dates != sorted(dates):
            errors.append(f"{path}: 日期未按升序排列")
        for date in dates:
            if not valid_date(date):
                errors.append(f"{path}: 非法日期 {date!r}")
            if date in seen_dates:
                errors.append(f"{path}: 重复交易日 {date}")
            seen_dates.add(date)

    pulse_dir = DATA_DIR / "pulses"
    for path in sorted(pulse_dir.glob("*.csv")) if pulse_dir.exists() else []:
        with path.open(encoding="utf-8") as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        checks += 1
        if reader.fieldnames != PULSE_HEADER:
            errors.append(f"{path}: 盘中数据表头不一致")
        captured = [row.get("captured_at") for row in rows]
        if len(captured) != len(set(captured)):
            errors.append(f"{path}: 存在重复 captured_at")
        if captured != sorted(captured):
            errors.append(f"{path}: captured_at 未按升序排列")

    sector_path = DATA_DIR / SECTOR_CSV
    if sector_path.exists():
        with sector_path.open(encoding="utf-8") as f:
            reader = csv.DictReader(f)
            sectors = list(reader)
        checks += 1
        if reader.fieldnames != SECTOR_HEADER:
            errors.append(f"{sector_path}: 表头与 SECTOR_HEADER 不一致")
        counts = Counter((row.get("date"), row.get("rank_type")) for row in sectors)
        for key, count in counts.items():
            if count != 5:
                errors.append(f"{sector_path}: {key} 应有 5 行，实际 {count} 行")

    checks += 1
    errors.extend(coverage_errors())

    daily_rows = load_daily_rows()
    daily = {row["date"]: row for row in daily_rows}
    checks += 2
    warnings = pulse_warnings(daily) + pool_warnings(daily)
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    checks += 1
    expected_count = f"共 {len(daily_rows)} 个交易日"
    if expected_count not in readme:
        errors.append(f"README 未包含正确统计：{expected_count}")
    for row in daily_rows[-10:]:
        if f"| {row['date']} |" not in readme:
            errors.append(f"README 最近 10 日缺少 {row['date']}")

    json_payloads = {}
    for filename in (
        "status.json", "latest.json", "global.json", "analysis.json", "scorecard.json"
    ):
        path = DATA_DIR / filename
        checks += 1
        if not path.exists():
            errors.append(f"缺少 {path}")
            continue
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as e:
            errors.append(f"{path}: JSON 无效（{e}）")
            continue
        if payload.get("schema_version") != 1:
            errors.append(f"{path}: schema_version 必须为 1")
        json_payloads[filename] = payload

    global_data = json_payloads.get("global.json") or {}
    if len(global_data.get("markets") or []) < 6:
        errors.append("global.json: 全球市场少于 6 个，跨市场覆盖不完整")
    macro = global_data.get("macro") or {}
    for key in ("vix", "us10y"):
        value = (macro.get(key) or {}).get("value")
        if not isinstance(value, (int, float)):
            errors.append(f"global.json: {key} 缺少最近有效值")
    health = global_data.get("health")
    if not isinstance(health, dict):
        errors.append("global.json: 缺少数据源健康状态")
    analysis = json_payloads.get("analysis.json") or {}
    score = analysis.get("score")
    if not isinstance(score, (int, float)) or not -100 <= score <= 100:
        errors.append("analysis.json: score 必须在 -100 到 100 之间")
    if len(analysis.get("signals") or []) < 6:
        errors.append("analysis.json: 分析信号少于 6 项")
    scorecard = json_payloads.get("scorecard.json") or {}
    if scorecard.get("status") not in ("collecting", "ready"):
        errors.append("scorecard.json: status 必须为 collecting 或 ready")
    if not isinstance(scorecard.get("signal_count"), int):
        errors.append("scorecard.json: signal_count 必须为整数")

    signal_dir = DATA_DIR / "signals"
    for path in sorted(signal_dir.glob("*.csv")) if signal_dir.exists() else []:
        with path.open(encoding="utf-8") as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        checks += 1
        captured = [row.get("captured_at") for row in rows]
        if captured != sorted(captured) or len(captured) != len(set(captured)):
            errors.append(f"{path}: captured_at 必须升序且唯一")
        for row in rows:
            score = row.get("score")
            try:
                valid_score = -100 <= float(score) <= 100
            except (TypeError, ValueError):
                valid_score = False
            if not valid_score:
                errors.append(f"{path}: 非法 score {score!r}")

    regime_path = DATA_DIR / "archive" / "daily_regime.csv"
    if regime_path.exists():
        import gzip
        with regime_path.open(encoding="utf-8") as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        checks += 1
        if reader.fieldnames != record_archive.REGIME_HEADER:
            errors.append(f"{regime_path}: 表头与 REGIME_HEADER 不一致")
        r_dates = [row.get("date") for row in rows]
        if r_dates != sorted(r_dates) or len(r_dates) != len(set(r_dates)):
            errors.append(f"{regime_path}: 日期必须升序且唯一")

        fenshi_dir = DATA_DIR / "archive" / "fenshi_1m"
        fenshi_files = sorted(fenshi_dir.glob("*.csv.gz")) if fenshi_dir.exists() else []
        if fenshi_files:
            checks += 1
            latest_fs = fenshi_files[-1]
            try:
                with gzip.open(latest_fs, "rt", encoding="utf-8") as f:
                    fs_reader = csv.DictReader(f)
                    if fs_reader.fieldnames != record_archive.FENSHI_HEADER:
                        errors.append(f"{latest_fs}: 分时表头与 FENSHI_HEADER 不一致")
            except OSError as e:
                errors.append(f"{latest_fs}: 压缩分时文件损坏（{e}）")

    # ::warning:: 会显示在 GitHub 这次运行的页面最上面
    for warning in warnings:
        print(f"::warning title=数对不上::{warning}")

    if errors:
        print("数据质量检查失败：", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1

    print(f"数据质量检查通过：{checks} 组检查，{len(daily_rows)} 个交易日，{len(warnings)} 处对不上")
    return 0


if __name__ == "__main__":
    sys.exit(main())
