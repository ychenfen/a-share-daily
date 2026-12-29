#!/usr/bin/env python3
"""全市场 A 股 1 分钟分时图分片录制器（零第三方依赖，面向 GitHub Releases 归档）。

架构设计：
1. list-symbols: 拉取全市场 ~5,200+ A 股代码表（东财数据中心主源 + 腾讯排行兜底）并附核心指数。
2. fetch-shard:  在 GitHub Actions Matrix 的 N 个独立 Runner IP 上分片并行抓 1 分钟分时图：
                 - 主源：东财 trends2 (ndays=1&iscr=1 含 09:15-09:25 竞价轨迹与均价 VWAP；
                         历史回补近 5 日自动切 ndays=5&iscr=1)
                 - 兜底：腾讯 web.ifzq.gtimg.cn 分钟分时接口（单股失败自动补齐）
                 - 首轮走了腾讯的，放慢速度再向东财要一遍：腾讯没有竞价，也没有每分钟的高低价
3. merge:        合并全部分片为一个压缩文件 fenshi_all_YYYY-MM-DD.csv.gz（约 17 MB/天），
                 校验完整率并生成带 SHA-256 校验码的 manifest.json，供上传 GitHub Releases
                 以及后续按月批量转存 Google Drive 后清理旧 Release。
"""

import argparse
import csv
import gzip
import hashlib
import http.client
import json
import ssl
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import zlib
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import snapshot  # noqa: E402

FENSHI_HEADER = ["code", "time", "open", "price", "high", "low", "vol", "amount", "avg_price"]

CORE_INDICES = [
    {"code": "SH000001", "secid": "1.000001", "name": "上证指数"},
    {"code": "SZ399001", "secid": "0.399001", "name": "深证成指"},
    {"code": "SZ399006", "secid": "0.399006", "name": "创业板指"},
    {"code": "SH000300", "secid": "1.000300", "name": "沪深300"},
    {"code": "SH000688", "secid": "1.000688", "name": "科创50"},
    {"code": "CSI1000", "secid": "1.000852", "name": "中证1000"},
]

_TLS = threading.local()
_SSL_CTX = ssl.create_default_context()
_EM_CB_LOCK = threading.Lock()
_EM_FAIL_STREAK = 0
_EM_SKIP_UNTIL = 0.0
# 第二遍：每只之间停多久；连着失败几只就歇一会儿再试
EM_RETRY_PAUSE = 0.35
EM_RETRY_STREAK = 5
EM_RETRY_REST = 45.0
MIN_ARCHIVE_START_DATE = "2026-11-23"


def _keepalive_get(url, decode="utf-8", timeout=8):
    """线程本地长连接 HTTP/1.1 Keep-Alive + gzip 压缩传输（将每分片 650 次跨洋 TLS 握手降至 3 次）。"""
    parsed = urllib.parse.urlsplit(url)
    host = parsed.netloc
    path = parsed.path or "/"
    if parsed.query:
        path = f"{path}?{parsed.query}"

    conns = getattr(_TLS, "conns", None)
    if conns is None:
        conns = {}
        _TLS.conns = conns

    key = (parsed.scheme, host)
    conn = conns.get(key)
    try:
        if conn is None:
            if parsed.scheme == "https":
                conn = http.client.HTTPSConnection(host, timeout=timeout, context=_SSL_CTX)
            else:
                conn = http.client.HTTPConnection(host, timeout=timeout)
            conns[key] = conn
        conn.timeout = timeout
        conn.request(
            "GET",
            path,
            headers={
                "User-Agent": snapshot.UA,
                "Accept": "*/*",
                "Accept-Encoding": "gzip, deflate",
                "Connection": "keep-alive",
            },
        )
        resp = conn.getresponse()
        raw = resp.read()
        if resp.status >= 400:
            raise RuntimeError(f"HTTP {resp.status}")
        enc = (resp.getheader("Content-Encoding") or "").lower()
        if "gzip" in enc:
            raw = gzip.decompress(raw)
        elif "deflate" in enc:
            try:
                raw = zlib.decompress(raw)
            except zlib.error:
                raw = zlib.decompress(raw, -zlib.MAX_WBITS)
        return raw.decode(decode, errors="replace")
    except Exception:
        conns.pop(key, None)
        try:
            if conn is not None:
                conn.close()
        except Exception:
            pass
        raise


def _curl_get(url, decode="utf-8", timeout=8):
    curl_timeout = max(5, min(int(timeout), 12))
    out = subprocess.run(
        [
            "curl", "-sS", "--compressed",
            "--connect-timeout", "4",
            "--max-time", str(curl_timeout),
            "-H", f"User-Agent: {snapshot.UA}",
            url,
        ],
        capture_output=True, timeout=curl_timeout + 5, check=True,
    ).stdout
    if not out.strip():
        raise RuntimeError("empty curl response")
    return out.decode(decode, errors="replace")


def http_get(url, decode="utf-8", timeout=10, retries=2, use_curl=True):
    """线程安全的零依赖 HTTP GET：优先复用 TLS Keep-Alive + gzip，失败自动重连并用 curl 兜底。"""
    last_err = None
    for attempt in range(retries + 1):
        try:
            return _keepalive_get(url, decode=decode, timeout=timeout)
        except Exception as err:
            last_err = err
            if attempt < retries:
                time.sleep(0.35 * (attempt + 1))

    if use_curl:
        try:
            return _curl_get(url, decode=decode, timeout=timeout)
        except Exception as curl_err:
            last_err = curl_err
    raise RuntimeError(f"GET 失败: {url} ({last_err})")


def code_to_secid(code):
    c = str(code).zfill(6)
    # 920 开头是北交所，在东财归 0. 开头
    return f"1.{c}" if c.startswith(("6", "9")) and not c.startswith("92") else f"0.{c}"


def code_to_qq(code):
    c = str(code)
    if c.startswith(("SH", "SZ", "CSI")):
        mapping = {
            "SH000001": "sh000001",
            "SZ399001": "sz399001",
            "SZ399006": "sz399006",
            "SH000300": "sh000300",
            "SH000688": "sh000688",
            "CSI1000": "sh000852",
        }
        return mapping.get(c, "")
    c = c.zfill(6)
    if c.startswith(("8", "4", "92")):
        return f"bj{c}"
    if c.startswith(("6", "9")):
        return f"sh{c}"
    return f"sz{c}"


def detect_recent_trading_window():
    """从上证指数 5 日分时提取已收盘交易日列表（含 15:00 收盘柱）与盘面最新交易日。

    主源走东财 trends2，当东财 push2his 故障断连时自动切腾讯 5 日分时 day/query，
    既防盘中半日残缺数据覆盖，又返回完整近 5 个已收盘交易日供自动补漏。
    """
    em_url = (
        "https://push2his.eastmoney.com/api/qt/stock/trends2/get"
        "?secid=1.000001"
        "&fields1=f1,f2,f3,f4,f5,f6,f7,f8,f9,f10,f11,f12,f13"
        "&fields2=f51,f52,f53,f54,f55,f56,f57,f58"
        "&ndays=5&iscr=1"
    )
    try:
        j = json.loads(http_get(em_url, timeout=5, retries=0, use_curl=False))
        trends = (j.get("data") or {}).get("trends") or []
        by_date = {}
        for line in trends:
            head = line.split(",", 1)[0]
            if " " not in head:
                continue
            d, tm = head.split(" ", 1)
            by_date.setdefault(d, set()).add(tm)
        if by_date:
            all_dates = sorted(by_date.keys())
            raw_latest = all_dates[-1]
            completed = [d for d in all_dates if "15:00" in by_date[d]]
            if completed:
                return completed, raw_latest
    except Exception:
        pass

    qq_url = "https://web.ifzq.gtimg.cn/appstock/app/day/query?code=sh000001"
    try:
        j = json.loads(http_get(qq_url, timeout=8, retries=1, use_curl=True))
        days = ((j.get("data") or {}).get("sh000001") or {}).get("data") or []
        by_date = {}
        for item in days:
            raw_d = str(item.get("date") or "")
            if len(raw_d) != 8:
                continue
            d = f"{raw_d[:4]}-{raw_d[4:6]}-{raw_d[6:8]}"
            tms = {ln.split(" ", 1)[0] for ln in (item.get("data") or []) if ln}
            by_date[d] = tms
        if by_date:
            all_dates = sorted(by_date.keys())
            raw_latest = all_dates[-1]
            completed = [d for d in all_dates if "1500" in by_date[d]]
            if completed:
                return completed, raw_latest
    except Exception as e:
        print(f"[warn] 东财与腾讯 5 日分时窗口探测均失败，回退至指数快照: {e}", file=sys.stderr)

    quotes, quote_date = snapshot.fetch_indexes()
    if not quotes or not quote_date:
        raise RuntimeError("无法获取上证指数行情日期")
    now_bj = datetime.now(snapshot.beijing_tz())
    today_bj = now_bj.strftime("%Y-%m-%d")
    if quote_date == today_bj and now_bj.strftime("%H:%M") < "15:02":
        raise RuntimeError(f"当前北京时间 {now_bj.strftime('%H:%M')} 尚未收盘 ({quote_date})，拒绝录制半日分时")
    return [quote_date], quote_date


def detect_latest_trading_date():
    completed, _ = detect_recent_trading_window()
    return completed[-1]


def fetch_all_a_share_symbols():
    """获取全市场 A 股列表（主源：东财数据中心；兜底：上交所+深交所/腾讯）。"""
    symbols = {}
    # 主源：datacenter-web.eastmoney.com RPT_DMSK_TS_STOCKNEW (仅需约 11 页)
    try:
        page = 1
        total_pages = 1
        while page <= total_pages and page <= 30:
            url = (
                "https://datacenter-web.eastmoney.com/api/data/v1/get"
                "?reportName=RPT_DMSK_TS_STOCKNEW"
                "&columns=SECURITY_CODE,SECURITY_NAME_ABBR"
                f"&pageNumber={page}&pageSize=500"
            )
            j = json.loads(http_get(url, timeout=15))
            res = j.get("result") or {}
            total_pages = int(res.get("pages") or 1)
            for row in res.get("data") or []:
                code = str(row.get("SECURITY_CODE") or "").strip().zfill(6)
                name = str(row.get("SECURITY_NAME_ABBR") or "").strip()
                if len(code) == 6 and code.isdigit():
                    symbols[code] = {"code": code, "secid": code_to_secid(code), "name": name}
            page += 1
            time.sleep(0.15)
    except Exception as e:
        print(f"[warn] 东财数据中心拉全市场名单异常: {e}", file=sys.stderr)

    # 若主源不足 4000 只，用腾讯排行接口兜底补齐
    if len(symbols) < 4000:
        print(f"[warn] 主源仅 {len(symbols)} 只，启用腾讯全A列表兜底", file=sys.stderr)
        try:
            offset = 0
            while offset < 6500:
                url = (
                    "https://proxy.finance.qq.com/cgi/cgi-bin/rank/hs/getBoardRankList"
                    f"?_appver=11.17.0&board_code=aStock&sort_type=price&direct=down"
                    f"&offset={offset}&count=200"
                )
                j = json.loads(http_get(url, timeout=15))
                items = (j.get("data") or {}).get("rank_list") or []
                if not items:
                    break
                for row in items:
                    raw_c = str(row.get("code") or "")
                    code = raw_c[-6:] if len(raw_c) >= 6 else ""
                    if len(code) == 6 and code.isdigit() and code not in symbols:
                        symbols[code] = {
                            "code": code,
                            "secid": code_to_secid(code),
                            "name": str(row.get("name") or ""),
                        }
                offset += 200
                time.sleep(0.1)
        except Exception as e:
            print(f"[warn] 腾讯兜底名单异常: {e}", file=sys.stderr)

    ordered = list(CORE_INDICES) + [symbols[k] for k in sorted(symbols)]
    return ordered


def parse_em_trends_lines(code, trends, date_str):
    rows = []
    for line in trends:
        if not line.startswith(date_str):
            continue
        parts = line.split(",")
        if len(parts) < 8:
            continue
        tm = parts[0].split(" ")[1] if " " in parts[0] else parts[0]
        rows.append({
            "code": code,
            "time": tm,
            "open": parts[1],
            "price": parts[2],
            "high": parts[3],
            "low": parts[4],
            "vol": parts[5],
            "amount": parts[6],
            "avg_price": parts[7],
        })
    return rows


def request_em_trends(secid, ndays):
    """向东财要一只的分时；连不上就抛异常。"""
    url = (
        "https://push2his.eastmoney.com/api/qt/stock/trends2/get"
        f"?secid={secid}"
        "&fields1=f1,f2,f3,f4,f5,f6,f7,f8,f9,f10,f11,f12,f13"
        "&fields2=f51,f52,f53,f54,f55,f56,f57,f58"
        f"&ndays={ndays}&iscr=1"
    )
    payload = json.loads(http_get(url, timeout=5, retries=0, use_curl=False))
    return (payload.get("data") or {}).get("trends") or []


def fetch_fenshi_eastmoney(secid, code, date_str, is_latest_day=True):
    """主源：东财 trends2 分时图（最新日含 09:15-09:25 竞价与均价；带连续故障熔断器）。"""
    global _EM_FAIL_STREAK, _EM_SKIP_UNTIL
    if time.monotonic() < _EM_SKIP_UNTIL:
        return []

    ndays_order = (1, 5) if is_latest_day else (5,)
    for ndays in ndays_order:
        try:
            trends = request_em_trends(secid, ndays)
            with _EM_CB_LOCK:
                _EM_FAIL_STREAK = 0
        except Exception:
            with _EM_CB_LOCK:
                _EM_FAIL_STREAK += 1
                if _EM_FAIL_STREAK >= 8:
                    _EM_SKIP_UNTIL = time.monotonic() + 180.0
            break
        rows = parse_em_trends_lines(code, trends, date_str)
        if rows:
            return rows
        if not trends:
            break
        if ndays == 1 and trends[-1][:10] <= date_str:
            break
    return []


def qq_volume_unit(lines):
    """腾讯累计成交量的单位折合多少股：科创板给的是股（1），其余给的是手（100）。

    用“成交额 ÷（量 × 价）”判断，不靠代码前缀。2026-12-29 以前没分，
    11-30—12-28 的包里腾讯来源的科创板成交量大了 100 倍（旧包用 fenshi_reader.py 读，见 docs/CORRECTIONS.md）。
    """
    for line in reversed(lines):
        try:
            price, volume, amount = (float(part) for part in line.split()[1:4])
        except ValueError:
            continue
        if price > 0 and volume > 0 and amount > 0:
            return 1 if amount / (volume * price) < 10 else 100
    return 100


def _parse_qq_minute_lines(code, lines):
    rows = []
    # 指数的点位不是价格，单位判断和均价都没有意义：量照抄（手），均价留空
    is_index = not code.isdigit()
    unit = 100 if is_index else qq_volume_unit(lines)
    prev_vol = 0.0
    prev_amt = 0.0
    for line in lines:
        parts = line.split()
        if len(parts) < 4:
            continue
        hhmm = parts[0]
        if len(hhmm) != 4:
            continue
        tm = f"{hhmm[:2]}:{hhmm[2:]}"
        price = parts[1]
        try:
            cum_vol = float(parts[2])
            cum_amt = float(parts[3])
            bar_vol = max(0.0, cum_vol - prev_vol)
            bar_amt = max(0.0, cum_amt - prev_amt)
            prev_vol, prev_amt = cum_vol, cum_amt
            avg_p = f"{cum_amt / (cum_vol * unit):.3f}" if cum_vol > 0 else price
            avg_p = "" if is_index else avg_p
        except ValueError:
            continue
        rows.append({
            "code": code,
            "time": tm,
            "open": price,
            "price": price,
            "high": price,
            "low": price,
            # 统一成手；按股给的会有零头，留两位小数，不丢数
            "vol": f"{bar_vol * unit / 100:.2f}".rstrip("0").rstrip("."),
            "amount": f"{bar_amt:.2f}",
            "avg_price": avg_p,
        })
    return rows


def fetch_fenshi_tencent(code, date_str, is_latest_day=True):
    """兜底源：腾讯分钟分时（最新日走 minute/query，近 5 日历史回补自动走 day/query）。"""
    qq_code = code_to_qq(code)
    if not qq_code:
        return []
    target_ymd = date_str.replace("-", "")

    if is_latest_day:
        url = f"https://web.ifzq.gtimg.cn/appstock/app/minute/query?code={qq_code}"
        try:
            j = json.loads(http_get(url, timeout=8, retries=1, use_curl=True))
            block = ((j.get("data") or {}).get(qq_code) or {}).get("data") or {}
            raw_date = str(block.get("date") or "")
            if raw_date == target_ymd:
                rows = _parse_qq_minute_lines(code, block.get("data") or [])
                if rows:
                    return rows
        except Exception:
            pass

    url_5d = f"https://web.ifzq.gtimg.cn/appstock/app/day/query?code={qq_code}"
    try:
        j = json.loads(http_get(url_5d, timeout=8, retries=1, use_curl=True))
    except Exception:
        return []
    days = ((j.get("data") or {}).get(qq_code) or {}).get("data") or []
    for entry in days:
        if isinstance(entry, dict) and str(entry.get("date") or "") == target_ymd:
            return _parse_qq_minute_lines(code, entry.get("data") or [])
    return []


def fetch_one_symbol(item, date_str, is_latest_day=True):
    code = item["code"]
    secid = item["secid"]
    rows = fetch_fenshi_eastmoney(secid, code, date_str, is_latest_day=is_latest_day)
    if rows:
        return code, "em", rows
    rows = fetch_fenshi_tencent(code, date_str, is_latest_day=is_latest_day)
    if rows:
        return code, "qq", rows
    return code, "fail", []


def upgrade_to_eastmoney(items, date_str, is_latest_day, budget):
    """第二遍：一只一只慢慢向东财要，返回 {代码: 行}。花完时间就停，没要到的照旧用腾讯的。

    首轮三个线程一起要，东财很快开始断开连接，熔断 180 秒，而一个分片一分钟就跑完了，
    所以 2026 年 12 月每天有四到八成的股票落到腾讯，缺竞价。
    """
    deadline = time.monotonic() + budget
    upgraded = {}
    streak = 0
    for item in items:
        if time.monotonic() >= deadline:
            break
        if streak >= EM_RETRY_STREAK:
            if time.monotonic() + EM_RETRY_REST >= deadline:
                break
            time.sleep(EM_RETRY_REST)
            streak = 0
        try:
            trends = request_em_trends(item["secid"], 1 if is_latest_day else 5)
            streak = 0
        except Exception:
            streak += 1
            continue
        rows = parse_em_trends_lines(item["code"], trends, date_str)
        if rows and rows[-1]["time"] == "15:00":
            upgraded[item["code"]] = rows
        time.sleep(EM_RETRY_PAUSE)
    return upgraded


def cmd_list_symbols(args):
    completed_dates, raw_latest_date = detect_recent_trading_window()
    latest_closed = completed_dates[-1]
    target_date = args.date or latest_closed
    candidate_dates = [
        d for d in reversed(completed_dates)
        if d >= MIN_ARCHIVE_START_DATE
    ]
    symbols = fetch_all_a_share_symbols()
    if args.limit and args.limit > 0:
        symbols = symbols[:args.limit]
    payload = {
        "schema_version": 1,
        "date": target_date,
        "latest_market_date": raw_latest_date,
        "latest_closed_date": latest_closed,
        "candidate_dates": candidate_dates,
        "is_latest_day": (target_date == raw_latest_date),
        "generated_at": datetime.now(snapshot.beijing_tz()).strftime("%Y-%m-%d %H:%M"),
        "count": len(symbols),
        "symbols": symbols,
    }
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(
        f"[list-symbols] date={target_date} (closed={latest_closed}, raw_latest={raw_latest_date}), "
        f"candidates={candidate_dates}, count={len(symbols)} -> {out_path}"
    )
    return 0


def cmd_fetch_shard(args):
    meta = json.loads(Path(args.symbols).read_text(encoding="utf-8"))
    date_str = args.date or meta["date"]
    is_latest_day = bool(meta.get("is_latest_day", True)) and (date_str == meta.get("latest_market_date", date_str))
    all_symbols = meta["symbols"]
    shard_items = [s for idx, s in enumerate(all_symbols) if idx % args.shard_total == args.shard_index]

    t0 = time.time()
    found = {}  # 代码 -> (来源, 行)

    def fetch_round(items, workers):
        with ThreadPoolExecutor(max_workers=workers) as ex:
            futures = [ex.submit(fetch_one_symbol, item, date_str, is_latest_day) for item in items]
            for fut in as_completed(futures):
                code, src, rows = fut.result()
                if rows:
                    found[code] = (src, rows)

    fetch_round(shard_items, args.workers)
    # 二次补漏：对首轮因瞬时断连失败的标的降速重试一轮
    failed_items = [item for item in shard_items if item["code"] not in found]
    if failed_items:
        time.sleep(1.5)
        fetch_round(failed_items, max(1, min(args.workers, 2)))
    failed = [item["code"] for item in shard_items if item["code"] not in found]

    # 走了腾讯的，慢慢再向东财要一遍
    budget = getattr(args, "em_budget", 0)
    if budget:
        fallback = [item for item in shard_items if found.get(item["code"], ("",))[0] == "qq"]
        for code, rows in upgrade_to_eastmoney(fallback, date_str, is_latest_day, budget).items():
            found[code] = ("em", rows)

    qq_codes = sorted(code for code, (src, _) in found.items() if src == "qq")
    qq_ok = len(qq_codes)
    em_ok = len(found) - qq_ok
    all_rows = [row for _, rows in found.values() for row in rows]
    all_rows.sort(key=lambda r: (r["code"], r["time"]))
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(out_path, "wt", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FENSHI_HEADER)
        w.writeheader()
        w.writerows(all_rows)

    stats = {
        "shard_index": args.shard_index,
        "shard_total": args.shard_total,
        "date": date_str,
        "requested": len(shard_items),
        "em_ok": em_ok,
        "qq_ok": qq_ok,
        "failed_count": len(failed),
        "failed_codes": sorted(failed)[:200],
        "qq_codes": qq_codes,
        "rows": len(all_rows),
        "elapsed_sec": round(time.time() - t0, 1),
    }
    stats_path = Path(args.stats_out) if args.stats_out else out_path.with_suffix(".stats.json")
    stats_path.write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")
    print(
        f"[shard {args.shard_index}/{args.shard_total}] req={len(shard_items)} "
        f"em={em_ok} qq={qq_ok} fail={len(failed)} rows={len(all_rows)} ({stats['elapsed_sec']}s)"
    )
    return 0


def cmd_merge(args):
    shards_dir = Path(args.shards_dir)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    date_str = args.date
    shard_csvs = sorted(shards_dir.rglob("shard_*.csv.gz"))
    shard_stats = sorted(shards_dir.rglob("*.stats.json"))
    if not shard_csvs:
        print("[merge] 未找到任何分片文件 shard_*.csv.gz", file=sys.stderr)
        return 1

    total_req = 0
    total_em = 0
    total_qq = 0
    total_fail = 0
    failed_sample = []
    qq_codes = []
    for sp in shard_stats:
        st = json.loads(sp.read_text(encoding="utf-8"))
        if not date_str:
            date_str = st.get("date")
        total_req += int(st.get("requested") or 0)
        total_em += int(st.get("em_ok") or 0)
        total_qq += int(st.get("qq_ok") or 0)
        total_fail += int(st.get("failed_count") or 0)
        failed_sample.extend(st.get("failed_codes") or [])
        qq_codes.extend(st.get("qq_codes") or [])

    if not date_str:
        print("[merge] 无法确定目标日期", file=sys.stderr)
        return 1

    out_gz = out_dir / f"fenshi_all_{date_str}.csv.gz"
    seen_codes = set()
    total_rows = 0
    has_auction_rows = 0

    with gzip.open(out_gz, "wt", encoding="utf-8", newline="") as out_f:
        writer = csv.writer(out_f)
        writer.writerow(FENSHI_HEADER)
        for gz_path in shard_csvs:
            with gzip.open(gz_path, "rt", encoding="utf-8", newline="") as in_f:
                reader = csv.reader(in_f)
                header = next(reader, None)
                if header != FENSHI_HEADER:
                    print(f"[merge] 分片表头不匹配: {gz_path} -> {header}", file=sys.stderr)
                    return 1
                for row in reader:
                    writer.writerow(row)
                    total_rows += 1
                    seen_codes.add(row[0])
                    if len(row) > 1 and "09:15" <= row[1] <= "09:25":
                        has_auction_rows += 1

    sha256 = hashlib.sha256()
    with out_gz.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            sha256.update(chunk)

    size_bytes = out_gz.stat().st_size
    coverage = (len(seen_codes) / total_req) if total_req > 0 else 0.0
    manifest = {
        "schema_version": 1,
        "date": date_str,
        "release_tag": f"fenshi-{date_str[:7]}",
        "file": out_gz.name,
        "size_bytes": size_bytes,
        "size_mb": round(size_bytes / (1024 * 1024), 2),
        "sha256": sha256.hexdigest(),
        "requested_symbols": total_req,
        "recorded_symbols": len(seen_codes),
        "coverage_pct": round(coverage * 100.0, 2),
        "em_ok": total_em,
        "qq_fallback_ok": total_qq,
        "failed_count": total_fail,
        "failed_sample": sorted(set(failed_sample))[:100],
        # 这些股票用的是腾讯分时：没有 9:15—9:25，每分钟开高低都等于收
        "qq_fallback_codes": sorted(set(qq_codes)),
        "scope": "沪深两市 A 股和 6 只指数，不含北交所",
        "total_rows": total_rows,
        "auction_rows_0915_0925": has_auction_rows,
        "shards": len(shard_csvs),
    }
    manifest_path = out_dir / f"fenshi_all_{date_str}.manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(
        f"[merge] {out_gz.name}: {len(seen_codes)}/{total_req} ({manifest['coverage_pct']}%), "
        f"rows={total_rows}, auction_rows={has_auction_rows}, size={manifest['size_mb']} MB, "
        f"sha256={manifest['sha256'][:12]}..."
    )

    if len(seen_codes) < args.min_symbols or coverage < args.min_coverage:
        print(
            f"[merge] 完整性门禁未通过: recorded={len(seen_codes)} (min={args.min_symbols}), "
            f"coverage={coverage:.2%} (min={args.min_coverage:.0%})",
            file=sys.stderr,
        )
        return 1
    return 0


def main():
    parser = argparse.ArgumentParser(description="全市场 A 股 1 分钟分时图分片录制器")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_list = sub.add_parser("list-symbols")
    p_list.add_argument("--date", default="", help="目标交易日 YYYY-MM-DD（留空自动取最近交易日）")
    p_list.add_argument("--out", required=True)
    p_list.add_argument("--limit", type=int, default=0, help="测试用：限制拉取前 N 只标的")

    p_shard = sub.add_parser("fetch-shard")
    p_shard.add_argument("--symbols", required=True)
    p_shard.add_argument("--shard-index", type=int, required=True)
    p_shard.add_argument("--shard-total", type=int, required=True)
    p_shard.add_argument("--date", default="")
    p_shard.add_argument("--workers", type=int, default=3)
    p_shard.add_argument("--em-budget", type=int, default=0,
                         help="走了腾讯的再慢慢向东财要一遍，最多花多少秒（0=不做）")
    p_shard.add_argument("--out", required=True)
    p_shard.add_argument("--stats-out", default="")

    p_merge = sub.add_parser("merge")
    p_merge.add_argument("--shards-dir", required=True)
    p_merge.add_argument("--date", default="")
    p_merge.add_argument("--out-dir", required=True)
    p_merge.add_argument("--min-symbols", type=int, default=4500)
    p_merge.add_argument("--min-coverage", type=float, default=0.88)

    args = parser.parse_args()
    if args.cmd == "list-symbols":
        return cmd_list_symbols(args)
    if args.cmd == "fetch-shard":
        return cmd_fetch_shard(args)
    if args.cmd == "merge":
        return cmd_merge(args)
    return 1


if __name__ == "__main__":
    sys.exit(main())
