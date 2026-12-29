#!/usr/bin/env python3
"""持续录制 A 股短线情绪明细档案（纯标准库，零第三方依赖）。

为什么需要持续录制：
- 东财涨停/炸板/跌停/强势股池仅保留最近 14 个交易日，过期即无法免费回溯；
- 5 分钟分时线仅保留约 30 个交易日；
- 盘口异动、逐笔和竞价过时不留痕（由 record_fine_daily.py 当天录制）。

每日由 repair.py 调用本文件的函数，缺哪天补哪天；也可以单独指定日期重录。
明细沉淀到 data/archive/：
- pools/YYYY-MM-DD_{zt,zb,dt,qs}.csv  涨停/炸板/跌停/强势股全量明细
- lhb/YYYY-MM-DD.csv                  龙虎榜（含官方异动上榜理由与买卖净额）
- prev_zt/YYYY-MM-DD.csv              昨日涨停股今日实际表现（溢价、大面、晋级）
- daily_regime.csv                    每日客观情绪读数（昨连板大面率、各板晋级率、最高板断板跌幅）
- fenshi_1m/YYYY-MM-DD.csv.gz         核心指数+连板/炸板/跌停/前排首板 1 分钟分时图（当日收盘含 09:15-09:25 竞价与分时均价）
- intraday_5m/YYYY-MM-DD.csv.gz       连板股（今日及昨日 lbc>=2）+ 指数的 5 分钟线压缩归档

取数失败和“今天确实没有”必须分开：没取到就不落盘，留着旧文件等下一次补，
不写空文件冒充 0 家（2026-12-18 的跌停池就是这样被写成 0 的）。
"""

import argparse
import csv
import gzip
import json
import os
import ssl
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import snapshot  # noqa: E402

ARCHIVE_DIR = snapshot.DATA_DIR / "archive"

ZT_HEADER = [
    "date", "code", "market", "name", "price", "pct", "amount", "ltsz",
    "hs", "lbc", "zttj_days", "zttj_ct", "fbt", "lbt", "fund", "zbc", "hybk",
]
ZB_HEADER = [
    "date", "code", "market", "name", "price", "ztp", "pct", "amount",
    "ltsz", "hs", "fbt", "zbc", "hybk",
]
DT_HEADER = [
    "date", "code", "market", "name", "price", "pct", "amount", "ltsz",
    "hs", "fund", "lbc", "open_cnt", "hybk",
]
QS_HEADER = [
    "date", "code", "market", "name", "price", "pct", "amount", "ltsz",
    "hs", "zttj_days", "zttj_ct", "hybk", "cc",
]
LHB_HEADER = [
    "date", "code", "name", "close", "pct", "net_amt", "buy_amt", "sell_amt", "explanation",
]
LHB_SEATS_HEADER = [
    "date", "side", "code", "dept_name", "buy", "sell", "net", "explanation",
]
PREV_ZT_HEADER = [
    "date", "prev_date", "code", "name", "prev_lbc", "prev_hybk",
    "open", "high", "low", "close", "prev_close",
    "open_pct", "close_pct", "intraday_dd_pct", "is_big_loss", "promoted",
]
REGIME_HEADER = [
    "date", "prev_date", "zt_cnt", "zb_cnt", "dt_cnt", "max_lbc", "lbc2_cnt",
    "prev_zt_cnt", "prev_lbc2_cnt", "prev_zt_prem_pct", "prev_lbc2_prem_pct",
    "prev_lbc2_dm_rate", "promote_1to2", "promote_2to3", "promote_3to4",
    "top_lbc_prev", "top_lbc_broken", "top_lbc_avg_pct",
]
M5_HEADER = ["code", "time", "open", "close", "high", "low", "vol", "amount", "source"]
FENSHI_HEADER = ["code", "time", "open", "price", "high", "low", "vol", "amount", "avg_price"]
DEFAULT_MAX_FENSHI = int(os.environ.get("ARCHIVE_MAX_FENSHI", "120"))

_LAST_FAST_REQ = 0.0
# 一个网站在这次运行里连着失败这么多次，后面直接放弃，把时间留给备用来源；下次运行重新开始数
GIVE_UP_AFTER = 4
_FAILURES = {}


def fast_fetch(url, decode="utf-8", timeout=15, min_interval=0.25):
    """带温和限速与 curl 回落的 HTTP GET（用于档案录制，避免触发东财 RST）。"""
    host = urllib.parse.urlsplit(url).hostname
    if _FAILURES.get(host, 0) >= GIVE_UP_AFTER:
        raise OSError(f"{host} 连着失败 {GIVE_UP_AFTER} 次，这次不再试")
    try:
        text = _fetch(url, decode, timeout, min_interval)
    except Exception:
        _FAILURES[host] = _FAILURES.get(host, 0) + 1
        raise
    _FAILURES[host] = 0
    return text


def _fetch(url, decode, timeout, min_interval):
    global _LAST_FAST_REQ
    wait = min_interval - (time.monotonic() - _LAST_FAST_REQ)
    if wait > 0:
        time.sleep(wait)
    _LAST_FAST_REQ = time.monotonic()

    headers = {"User-Agent": snapshot.UA}
    try:
        req = urllib.request.Request(url, headers=headers)
        ctx = ssl.create_default_context()
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
            return resp.read().decode(decode, errors="replace")
    except (urllib.error.URLError, OSError, ssl.SSLError) as first_err:
        out = subprocess.run(
            ["curl", "-sS", "--compressed", "--max-time", str(timeout),
             "-H", f"User-Agent: {snapshot.UA}", url],
            capture_output=True, timeout=timeout + 10, check=True,
        ).stdout
        if not out.strip():
            raise RuntimeError(f"请求返回空: {url}") from first_err
        return out.decode(decode, errors="replace")


def is_bj(code):
    """北交所：8、4 开头的老代码和 920 开头的新代码。"""
    return str(code).startswith(("8", "4", "92"))


def code_to_secid(code):
    c = str(code)
    return f"1.{c}" if c.startswith(("6", "9")) and not is_bj(c) else f"0.{c}"


def code_to_tencent(code):
    c = str(code)
    if is_bj(c):
        return f"bj{c}"
    return f"sh{c}" if c.startswith(("6", "9")) else f"sz{c}"


def write_csv_atomic(path, fieldnames, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)
    tmp.replace(path)
    return path


def fetch_topic_pool(date_compact, endpoint, sort, pagesize=500, tries=3):
    """取一份名单。失败返回 None；返回 [] 只表示接口明确回答“没有”。

    注意：过了保留期的日子，接口同样回答“没有”，所以是不是真的 0 家要由调用方判断。
    """
    url = (
        f"https://push2ex.eastmoney.com/{endpoint}"
        "?ut=7eea3edcaed734bea9cbfc24409ed989&dpt=wz.ztzt"
        f"&Pageindex=0&pagesize={pagesize}&sort={sort}&date={date_compact}"
    )
    for attempt in range(tries):
        try:
            payload = json.loads(fast_fetch(url, min_interval=0.4 + 1.6 * attempt))
        except Exception as e:
            print(f"  [archive] {endpoint} {date_compact} 第 {attempt + 1} 次失败: {e}",
                  file=sys.stderr)
            continue
        if payload.get("rc") not in (0, None):
            print(f"  [archive] {endpoint} {date_compact} 返回 rc={payload.get('rc')}",
                  file=sys.stderr)
            continue
        data = payload.get("data") or {}
        pool = data.get("pool") or []
        expected = min(int(data.get("tc") or 0), pagesize)
        distinct = min(len({item.get(key) for item in pool}) for key in ("c", "n"))
        if distinct < max(expected, len(pool)):
            # 接口偶尔串行：几行的代码、名称、价格互相混了，总条数却是对的。
            # 2026-11-23、11-25 的涨停名单就这样漏了 12 只和 9 只
            print(f"  [archive] {endpoint} {date_compact} 名单有重复或不全，重取",
                  file=sys.stderr)
            continue
        return pool
    return None


def parse_zt_rows(date_str, pool):
    rows = []
    for x in pool:
        zttj = x.get("zttj") or {}
        p = x.get("p")
        rows.append({
            "date": date_str,
            "code": str(x.get("c", "")).zfill(6),
            "market": x.get("m", ""),
            "name": x.get("n", ""),
            "price": f"{p / 1000.0:.2f}" if isinstance(p, (int, float)) else "",
            "pct": f"{x['zdp']:.2f}" if isinstance(x.get("zdp"), (int, float)) else "",
            "amount": int(x["amount"]) if isinstance(x.get("amount"), (int, float)) else "",
            "ltsz": int(x["ltsz"]) if isinstance(x.get("ltsz"), (int, float)) else "",
            "hs": f"{x['hs']:.2f}" if isinstance(x.get("hs"), (int, float)) else "",
            "lbc": int(x.get("lbc") or 1),
            "zttj_days": zttj.get("days", ""),
            "zttj_ct": zttj.get("ct", ""),
            "fbt": x.get("fbt", ""),
            "lbt": x.get("lbt", ""),
            "fund": int(x["fund"]) if isinstance(x.get("fund"), (int, float)) else "",
            "zbc": int(x.get("zbc") or 0),
            "hybk": x.get("hybk", ""),
        })
    rows.sort(key=lambda r: (-int(r["lbc"]), str(r["fbt"]), r["code"]))
    return rows


def parse_zb_rows(date_str, pool):
    rows = []
    for x in pool:
        p, ztp = x.get("p"), x.get("ztp")
        rows.append({
            "date": date_str,
            "code": str(x.get("c", "")).zfill(6),
            "market": x.get("m", ""),
            "name": x.get("n", ""),
            "price": f"{p / 1000.0:.2f}" if isinstance(p, (int, float)) else "",
            "ztp": f"{ztp / 1000.0:.2f}" if isinstance(ztp, (int, float)) else "",
            "pct": f"{x['zdp']:.2f}" if isinstance(x.get("zdp"), (int, float)) else "",
            "amount": int(x["amount"]) if isinstance(x.get("amount"), (int, float)) else "",
            "ltsz": int(x["ltsz"]) if isinstance(x.get("ltsz"), (int, float)) else "",
            "hs": f"{x['hs']:.2f}" if isinstance(x.get("hs"), (int, float)) else "",
            "fbt": x.get("fbt", ""),
            "zbc": int(x.get("zbc") or 0),
            "hybk": x.get("hybk", ""),
        })
    rows.sort(key=lambda r: (str(r["fbt"]), r["code"]))
    return rows


def parse_dt_rows(date_str, pool):
    rows = []
    for x in pool:
        p = x.get("p")
        rows.append({
            "date": date_str,
            "code": str(x.get("c", "")).zfill(6),
            "market": x.get("m", ""),
            "name": x.get("n", ""),
            "price": f"{p / 1000.0:.2f}" if isinstance(p, (int, float)) else "",
            "pct": f"{x['zdp']:.2f}" if isinstance(x.get("zdp"), (int, float)) else "",
            "amount": int(x["amount"]) if isinstance(x.get("amount"), (int, float)) else "",
            "ltsz": int(x["ltsz"]) if isinstance(x.get("ltsz"), (int, float)) else "",
            "hs": f"{x['hs']:.2f}" if isinstance(x.get("hs"), (int, float)) else "",
            "fund": int(x["fund"]) if isinstance(x.get("fund"), (int, float)) else "",
            "lbc": int(x.get("days") or x.get("lbc") or 1),
            "open_cnt": int(x.get("oc") or 0),
            "hybk": x.get("hybk", ""),
        })
    rows.sort(key=lambda r: (r["code"],))
    return rows


def parse_qs_rows(date_str, pool):
    rows = []
    for x in pool:
        zttj = x.get("zttj") or {}
        p = x.get("p")
        rows.append({
            "date": date_str,
            "code": str(x.get("c", "")).zfill(6),
            "market": x.get("m", ""),
            "name": x.get("n", ""),
            "price": f"{p / 1000.0:.2f}" if isinstance(p, (int, float)) else "",
            "pct": f"{x['zdp']:.2f}" if isinstance(x.get("zdp"), (int, float)) else "",
            "amount": int(x["amount"]) if isinstance(x.get("amount"), (int, float)) else "",
            "ltsz": int(x["ltsz"]) if isinstance(x.get("ltsz"), (int, float)) else "",
            "hs": f"{x['hs']:.2f}" if isinstance(x.get("hs"), (int, float)) else "",
            "zttj_days": zttj.get("days", ""),
            "zttj_ct": zttj.get("ct", ""),
            "hybk": x.get("hybk", ""),
            "cc": x.get("cc", ""),
        })
    rows.sort(key=lambda r: (r["code"],))
    return rows


def fetch_lhb_rows(date_str):
    """拉取当日龙虎榜（含官方 3日/10日 异动上榜理由与买卖净额）。任何一页失败返回 None。"""
    rows = []
    seen = set()
    for page in range(1, 5):
        url = (
            "https://datacenter-web.eastmoney.com/api/data/v1/get"
            "?reportName=RPT_DAILYBILLBOARD_DETAILSNEW"
            "&columns=SECURITY_CODE,SECURITY_NAME_ABBR,TRADE_DATE,CLOSE_PRICE,"
            "CHANGE_RATE,BILLBOARD_NET_AMT,BILLBOARD_BUY_AMT,BILLBOARD_SELL_AMT,EXPLANATION"
            f"&pageNumber={page}&pageSize=100&filter=(TRADE_DATE%3D%27{date_str}%27)"
        )
        try:
            j = json.loads(fast_fetch(url, min_interval=0.35))
        except Exception as e:
            print(f"  [archive] 龙虎榜 {date_str} 第 {page} 页失败: {e}", file=sys.stderr)
            return None
        result = j.get("result") or {}
        data = result.get("data") or []
        if not data:
            break
        for x in data:
            code = str(x.get("SECURITY_CODE", "")).zfill(6)
            expl = (x.get("EXPLANATION") or "").replace("\n", " ").strip()
            key = (code, expl)
            if key in seen:
                continue
            seen.add(key)
            rows.append({
                "date": date_str,
                "code": code,
                "name": x.get("SECURITY_NAME_ABBR", ""),
                "close": x.get("CLOSE_PRICE", ""),
                "pct": x.get("CHANGE_RATE", ""),
                "net_amt": x.get("BILLBOARD_NET_AMT", ""),
                "buy_amt": x.get("BILLBOARD_BUY_AMT", ""),
                "sell_amt": x.get("BILLBOARD_SELL_AMT", ""),
                "explanation": expl,
            })
        if page >= int(result.get("pages") or 1):
            break
    rows.sort(key=lambda r: (r["code"], r["explanation"]))
    return rows


def fetch_lhb_seats_rows(date_str):
    """拉取当日龙虎榜买五/卖五营业部席位明细。任何一页失败返回 None。"""
    rows = []
    seen = set()
    reports = (
        ("buy", "RPT_BILLBOARD_DAILYDETAILSBUY"),
        ("sell", "RPT_BILLBOARD_DAILYDETAILSSELL"),
    )
    for side, report_name in reports:
        for page in range(1, 6):
            url = (
                "https://datacenter-web.eastmoney.com/api/data/v1/get"
                f"?reportName={report_name}&columns=ALL"
                f"&pageNumber={page}&pageSize=500&filter=(TRADE_DATE%3D%27{date_str}%27)"
            )
            try:
                j = json.loads(fast_fetch(url, min_interval=0.3))
            except Exception as e:
                print(f"  [archive] 龙虎榜席位({side}) {date_str} 失败: {e}", file=sys.stderr)
                return None
            result = j.get("result") or {}
            data = result.get("data") or []
            if not data:
                break
            for x in data:
                code = str(x.get("SECURITY_CODE", "")).zfill(6)
                dept = (x.get("OPERATEDEPT_NAME") or "").strip()
                expl = (x.get("EXPLANATION") or "").replace("\n", " ").strip()
                key = (side, code, dept, expl, str(x.get("BUY", "")), str(x.get("SELL", "")))
                if key in seen:
                    continue
                seen.add(key)
                rows.append({
                    "date": date_str,
                    "side": side,
                    "code": code,
                    "dept_name": dept,
                    "buy": x.get("BUY", ""),
                    "sell": x.get("SELL", ""),
                    "net": x.get("NET", ""),
                    "explanation": expl,
                })
            if page >= int(result.get("pages") or 1):
                break
    rows.sort(key=lambda r: (r["code"], r["side"], r["dept_name"]))
    return rows


def fetch_tencent_quotes(codes):
    """批量拉取腾讯实时/收盘行情，每次 50 只。"""
    out = {}
    code_list = list(dict.fromkeys(codes))
    for i in range(0, len(code_list), 50):
        batch = code_list[i:i + 50]
        q = ",".join(code_to_tencent(c) for c in batch)
        try:
            raw = fast_fetch(f"https://qt.gtimg.cn/q={q}", decode="gbk", min_interval=0.25)
        except Exception as e:
            print(f"  [archive] 腾讯批量行情失败: {e}", file=sys.stderr)
            continue
        for line in raw.split(";"):
            line = line.strip()
            if not line.startswith("v_") or '="' not in line:
                continue
            fields = line[line.index('"') + 1:line.rindex('"')].split("~")
            if len(fields) < 35:
                continue
            code = fields[2].zfill(6)
            try:
                prev_c = float(fields[4])
                op = float(fields[5])
                now_p = float(fields[3])
                hi = float(fields[33])
                lo = float(fields[34])
                pct = float(fields[32])
                bid1_v = int(float(fields[10])) if fields[10] else 0
                ask1_v = int(float(fields[20])) if fields[20] else 0
            except (ValueError, IndexError):
                continue
            qdate = fields[30][:8] if len(fields[30]) >= 8 else ""
            out[code] = {
                "date": f"{qdate[:4]}-{qdate[4:6]}-{qdate[6:8]}" if len(qdate) == 8 else "",
                "suspended": op <= 0,
                "open": op,
                "high": hi,
                "low": lo,
                "close": now_p,
                "prev_close": prev_c,
                "pct": pct,
                "bid1_vol": bid1_v,
                "ask1_vol": ask1_v,
            }
    return out


def fetch_daily_bar_for_date(code, date_str):
    """回补历史交易日时，用东财日线接口拿指定日期的真实 OHLC。

    接口认得这只票、却没有这一天的线，就是停牌；连不上或不认得返回 None。
    """
    dt_c = date_str.replace("-", "")
    url = (
        "https://push2his.eastmoney.com/api/qt/stock/kline/get"
        f"?secid={code_to_secid(code)}&fields1=f1,f2&fields2=f51,f52,f53,f54,f55,f59,f60"
        f"&klt=101&fqt=0&beg={dt_c}&end={dt_c}"
    )
    try:
        j = json.loads(fast_fetch(url, min_interval=0.15))
    except Exception:
        return None
    data = j.get("data")
    if not data:
        return None
    kl = data.get("klines") or []
    if not kl or not kl[0].startswith(date_str):
        return {"date": date_str, "suspended": True}
    parts = kl[0].split(",")
    op, cl, hi, lo, pct, change = (float(value) for value in parts[1:7])
    prev_c = round(cl - change, 3)
    return {
        "date": date_str,
        "open": op,
        "high": hi,
        "low": lo,
        "close": cl,
        "prev_close": prev_c,
        "pct": pct,
    }


def fetch_5m_sina(secid, code_label, date_str):
    """5 分钟线的备用来源，约能往回翻 40 个交易日。

    和东财的切分差几秒，约一成多的 K 线高开低收差一两分钱；成交量换成“手”，和东财一致。
    """
    market, code = secid.split(".")
    symbol = ("sh" if market == "1" else "bj" if is_bj(code) else "sz") + code
    age = (datetime.now(snapshot.beijing_tz()).replace(tzinfo=None)
           - datetime.strptime(date_str, "%Y-%m-%d")).days
    url = (
        "https://quotes.sina.cn/cn/api/json_v2.php/CN_MarketDataService.getKLineData"
        f"?symbol={symbol}&scale=5&ma=no&datalen={min(1970, 48 * (age + 2))}"
    )
    try:
        bars = json.loads(fast_fetch(url, min_interval=0.4)) or []
    except Exception:
        return []
    return [
        {
            "code": code_label,
            "time": bar["day"][11:16],
            **{name: f"{float(bar[name]):.2f}" for name in ("open", "close", "high", "low")},
            "vol": f"{float(bar['volume']) / 100:.0f}",
            "amount": f"{float(bar.get('amount') or 0):.2f}",
            "source": "sina",
        }
        for bar in bars if bar["day"].startswith(date_str)
    ]


def fetch_5m_day_bars(secid, code_label, date_str):
    """某个交易日的 5 分钟线：先问东财，没有再问新浪。"""
    dt_c = date_str.replace("-", "")
    url = (
        "https://push2his.eastmoney.com/api/qt/stock/kline/get"
        f"?secid={secid}&fields1=f1,f2&fields2=f51,f52,f53,f54,f55,f56,f57"
        f"&klt=5&fqt=0&beg={dt_c}&end={dt_c}"
    )
    try:
        j = json.loads(fast_fetch(url, min_interval=0.18))
    except Exception:
        j = {}
    kl = (j.get("data") or {}).get("klines") or []
    rows = []
    for line in kl:
        parts = line.split(",")
        if not parts[0].startswith(date_str):
            continue
        tm = parts[0].split(" ")[1] if " " in parts[0] else parts[0]
        rows.append({
            "code": code_label,
            "time": tm,
            "open": parts[1],
            "close": parts[2],
            "high": parts[3],
            "low": parts[4],
            "vol": parts[5],
            "amount": parts[6],
            "source": "em",
        })
    return rows or fetch_5m_sina(secid, code_label, date_str)


def find_prev_zt_file(date_str):
    pool_dir = ARCHIVE_DIR / "pools"
    if not pool_dir.exists():
        return None, []
    candidates = sorted(
        p for p in pool_dir.glob("*_zt.csv") if p.name[:10] < date_str
    )
    if not candidates:
        return None, []
    latest = candidates[-1]
    prev_date = latest.name[:10]
    with latest.open(encoding="utf-8") as f:
        return prev_date, list(csv.DictReader(f))


def outcome_quotes(codes, date_str, use_live_quotes):
    """这些股票在 date_str 的行情。当天的先问腾讯，其余逐只问东财日线；停牌的带 suspended。"""
    quotes = {}
    if use_live_quotes:
        quotes = {
            code: quote for code, quote in fetch_tencent_quotes(codes).items()
            if quote.get("date") == date_str
        }
    for code in codes:
        if code not in quotes:
            bar = fetch_daily_bar_for_date(code, date_str)
            if bar:
                quotes[code] = bar
    return quotes


def is_tracked(row):
    """昨日涨停只跟踪沪深、非 ST。"""
    return not is_bj(row["code"]) and "ST" not in row["name"]


def compute_prev_zt_outcomes_and_regime(date_str, zt_rows, zb_rows, dt_rows,
                                        use_live_quotes=True, prev_day=None, quotes=None):
    """根据前一日归档涨停池和今日真实行情，计算昨涨停溢价、昨连板大面率与各板晋级率。

    prev_day 是真实的上一个交易日；归档里最近的一份如果不是它，就当作没有，
    不拿更早一天的名单冒充“昨日涨停”。今天停牌的没有表现可算，不列、不进平均。
    """
    prev_date, prev_rows = find_prev_zt_file(date_str)
    if prev_day and prev_date != prev_day:
        prev_date, prev_rows = prev_day, []
    today_zt_codes = {r["code"] for r in zt_rows}

    valid_today = [r for r in zt_rows if is_tracked(r)]
    max_lbc = max([int(r["lbc"]) for r in valid_today], default=0)
    lbc2_cnt = sum(1 for r in valid_today if int(r["lbc"]) >= 2)

    regime = {
        "date": date_str,
        "prev_date": prev_date or "",
        "zt_cnt": len(zt_rows),
        "zb_cnt": len(zb_rows),
        "dt_cnt": len(dt_rows),
        "max_lbc": max_lbc,
        "lbc2_cnt": lbc2_cnt,
        "prev_zt_cnt": "",
        "prev_lbc2_cnt": "",
        "prev_zt_prem_pct": "",
        "prev_lbc2_prem_pct": "",
        "prev_lbc2_dm_rate": "",
        "promote_1to2": "",
        "promote_2to3": "",
        "promote_3to4": "",
        "top_lbc_prev": "",
        "top_lbc_broken": "",
        "top_lbc_avg_pct": "",
    }
    if not prev_rows:
        return [], regime

    prev_valid = [r for r in prev_rows if is_tracked(r)]
    if quotes is None:
        quotes = outcome_quotes([r["code"] for r in prev_valid], date_str, use_live_quotes)

    outcome_rows = []
    all_pcts, lbc2_pcts = [], []
    lbc2_big_loss = 0
    by_lbc = {1: [0, 0], 2: [0, 0], 3: [0, 0]}  # [promoted, total]
    prev_top_lbc = max([int(r["lbc"]) for r in prev_valid], default=0)
    top_pcts = []
    top_promoted = 0

    for r in prev_valid:
        c = r["code"]
        q = quotes.get(c)
        if not q or q.get("suspended") or not q.get("prev_close"):
            continue
        prev_lbc = int(r["lbc"])
        prev_c = q["prev_close"]
        open_pct = (q["open"] / prev_c - 1.0) * 100.0
        close_pct = q["pct"]
        intraday_dd = (q["high"] - q["close"]) / prev_c * 100.0
        is_big_loss = 1 if (close_pct <= -5.0 or intraday_dd >= 10.0) else 0
        promoted = 1 if c in today_zt_codes else 0

        outcome_rows.append({
            "date": date_str,
            "prev_date": prev_date,
            "code": c,
            "name": r["name"],
            "prev_lbc": prev_lbc,
            "prev_hybk": r.get("hybk", ""),
            "open": f"{q['open']:.2f}",
            "high": f"{q['high']:.2f}",
            "low": f"{q['low']:.2f}",
            "close": f"{q['close']:.2f}",
            "prev_close": f"{prev_c:.2f}",
            "open_pct": f"{open_pct:.2f}",
            "close_pct": f"{close_pct:.2f}",
            "intraday_dd_pct": f"{intraday_dd:.2f}",
            "is_big_loss": is_big_loss,
            "promoted": promoted,
        })

        all_pcts.append(close_pct)
        if prev_lbc >= 2:
            lbc2_pcts.append(close_pct)
            lbc2_big_loss += is_big_loss
        if prev_lbc in by_lbc:
            by_lbc[prev_lbc][1] += 1
            by_lbc[prev_lbc][0] += promoted
        if prev_lbc == prev_top_lbc and prev_top_lbc >= 2:
            top_pcts.append(close_pct)
            top_promoted += promoted

    outcome_rows.sort(key=lambda r: (-int(r["prev_lbc"]), r["code"]))

    def fmt_rate(p, tot):
        return f"{100.0 * p / tot:.1f}" if tot > 0 else ""

    regime["prev_zt_cnt"] = len(all_pcts)
    regime["prev_lbc2_cnt"] = len(lbc2_pcts)
    if all_pcts:
        regime["prev_zt_prem_pct"] = f"{sum(all_pcts) / len(all_pcts):.2f}"
    if lbc2_pcts:
        regime["prev_lbc2_prem_pct"] = f"{sum(lbc2_pcts) / len(lbc2_pcts):.2f}"
        regime["prev_lbc2_dm_rate"] = f"{100.0 * lbc2_big_loss / len(lbc2_pcts):.1f}"
    regime["promote_1to2"] = fmt_rate(*by_lbc[1])
    regime["promote_2to3"] = fmt_rate(*by_lbc[2])
    regime["promote_3to4"] = fmt_rate(*by_lbc[3])
    if top_pcts:
        regime["top_lbc_prev"] = prev_top_lbc
        regime["top_lbc_broken"] = 1 if top_promoted == 0 else 0
        regime["top_lbc_avg_pct"] = f"{sum(top_pcts) / len(top_pcts):.2f}"

    return outcome_rows, regime


def upsert_regime_row(regime_row):
    path = ARCHIVE_DIR / "daily_regime.csv"
    rows = []
    if path.exists():
        with path.open(encoding="utf-8") as f:
            rows = [r for r in csv.DictReader(f) if r["date"] != regime_row["date"]]
    rows.append({k: str(regime_row.get(k, "")) for k in REGIME_HEADER})
    rows.sort(key=lambda r: r["date"])
    return write_csv_atomic(path, REGIME_HEADER, rows)


def fetch_fenshi_1m_day(secid, code_label, date_str):
    """拉取指定交易日 1 分钟分时图（含分时均价 avg_price）。

    优先尝试 ndays=1&iscr=1：若目标日恰为最近交易日，可完整拿到 256 条
    （含 09:15-09:25 集合竞价逐分钟轨迹 + 09:30-15:00 交易分时）。
    若目标日在最近 5 个交易日内但非最新日，自动回落到 ndays=5&iscr=1 提取当日 241 条。
    """
    for ndays in (1, 5):
        url = (
            "https://push2his.eastmoney.com/api/qt/stock/trends2/get"
            f"?secid={secid}"
            "&fields1=f1,f2,f3,f4,f5,f6,f7,f8,f9,f10,f11,f12,f13"
            "&fields2=f51,f52,f53,f54,f55,f56,f57,f58"
            f"&ndays={ndays}&iscr=1"
        )
        try:
            j = json.loads(fast_fetch(url, min_interval=0.16))
        except Exception:
            continue
        trends = (j.get("data") or {}).get("trends") or []
        rows = []
        for line in trends:
            if not line.startswith(date_str):
                continue
            parts = line.split(",")
            if len(parts) < 8:
                continue
            tm = parts[0].split(" ")[1] if " " in parts[0] else parts[0]
            rows.append({
                "code": code_label,
                "time": tm,
                "open": parts[1],
                "price": parts[2],
                "high": parts[3],
                "low": parts[4],
                "vol": parts[5],
                "amount": parts[6],
                "avg_price": parts[7],
            })
        if rows:
            return rows
    return []


def select_fenshi_targets(zt_rows, prev_rows, zb_rows, dt_rows, max_symbols=DEFAULT_MAX_FENSHI):
    """按研究优先级挑选当日录制 1 分钟分时图的标的清单（含指数，去重且可控上限）。"""
    targets = [
        ("1.000001", "SH000001"),
        ("0.399006", "SZ399006"),
        ("1.000852", "CSI1000"),
    ]
    seen = set()

    def add_codes(codes):
        for c in codes:
            if len(targets) >= max_symbols + 3:
                return
            if not c or c in seen or is_bj(c):
                continue
            seen.add(c)
            targets.append((code_to_secid(c), c))

    # 1. 今日连板 + 昨日连板（最高优先级）
    add_codes([r["code"] for r in zt_rows if int(r.get("lbc") or 1) >= 2])
    add_codes([r["code"] for r in prev_rows if int(r.get("lbc") or 1) >= 2])
    # 2. 今日炸板池 + 跌停池（分歧/回封/核按钮核心样本）
    add_codes([r["code"] for r in zb_rows])
    add_codes([r["code"] for r in dt_rows])
    # 3. 今日前排首板（按首封时间升序、成交额降序）+ 昨日首板
    first_today = sorted(
        (r for r in zt_rows if int(r.get("lbc") or 1) == 1),
        key=lambda r: (int(r.get("fbt") or 150000), -int(r.get("amount") or 0)),
    )
    add_codes([r["code"] for r in first_today])
    add_codes([r["code"] for r in prev_rows if int(r.get("lbc") or 1) == 1])
    return targets


def record_fenshi_1m(date_str, zt_rows, prev_rows, zb_rows, dt_rows, max_symbols=DEFAULT_MAX_FENSHI):
    """压缩录制当日 1 分钟分时数据（含 09:15-09:25 竞价轨迹与分时均价）。"""
    targets = select_fenshi_targets(zt_rows, prev_rows, zb_rows, dt_rows, max_symbols=max_symbols)
    all_rows = []
    ok_syms = 0
    for secid, label in targets:
        bars = fetch_fenshi_1m_day(secid, label, date_str)
        if bars:
            ok_syms += 1
            all_rows.extend(bars)

    if not all_rows:
        return None
    path = ARCHIVE_DIR / "fenshi_1m" / f"{date_str}.csv.gz"
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".gz.tmp")
    with gzip.open(tmp, "wt", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FENSHI_HEADER)
        w.writeheader()
        w.writerows(all_rows)
    tmp.replace(path)
    return path, ok_syms, len(all_rows)


def record_intraday_5m(date_str, zt_rows, prev_rows):
    """压缩录制当日及昨日连板股(lbc>=2) + 上证/中证1000 的 5 分钟线。"""
    codes = set()
    for r in zt_rows:
        if int(r["lbc"]) >= 2 and not is_bj(r["code"]):
            codes.add(r["code"])
    for r in prev_rows:
        if int(r["lbc"]) >= 2 and not is_bj(r["code"]):
            codes.add(r["code"])

    targets = [("1.000001", "SH000001"), ("1.000852", "CSI1000")] + [
        (code_to_secid(c), c) for c in sorted(codes)
    ]
    all_bars = []
    got = 0
    for secid, label in targets:
        bars = fetch_5m_day_bars(secid, label, date_str)
        got += bool(bars)
        all_bars.extend(bars)

    if not all_bars:
        return None
    path = ARCHIVE_DIR / "intraday_5m" / f"{date_str}.csv.gz"
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".gz.tmp")
    with gzip.open(tmp, "wt", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=M5_HEADER)
        w.writeheader()
        w.writerows(all_bars)
    tmp.replace(path)
    if got < len(targets):
        print(f"  [archive] {date_str} 5 分钟线只取到 {got}/{len(targets)} 只", file=sys.stderr)
    return path, got, len(all_bars)


def m5_targets(zt_rows, prev_rows):
    """这一天 5 分钟线应该有多少只（两只指数 + 今日和昨日的连板股）。"""
    codes = {
        r["code"] for r in [*zt_rows, *prev_rows]
        if int(r["lbc"]) >= 2 and not is_bj(r["code"])
    }
    return len(codes) + 2


POOL_SPECS = {
    "zt": ("getTopicZTPool", "fbt%3Aasc", ZT_HEADER, parse_zt_rows),
    "zb": ("getTopicZBPool", "fbt%3Aasc", ZB_HEADER, parse_zb_rows),
    "dt": ("getTopicDTPool", "fund%3Aasc", DT_HEADER, parse_dt_rows),
    "qs": ("getTopicQSPool", "zdp%3Adesc", QS_HEADER, parse_qs_rows),
}


def pool_path(date_str, kind):
    return ARCHIVE_DIR / "pools" / f"{date_str}_{kind}.csv"


def read_pool(date_str, kind):
    """读回归档的名单；文件不在返回 None。"""
    path = pool_path(date_str, kind)
    if not path.exists():
        return None
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def record_pools(date_str, expected=None):
    """录四份名单，全部取到才返回 True；没取到的不落盘，留着旧文件等下一次。

    交易日的涨停池、强势池不可能是空的，空的就是没取到（或者已经过了保留期）。
    炸板、跌停可能真的是 0 家：expected 里（日表记下的家数）大于 0 而这里是空的，也算没取到。
    """
    expected = expected or {}
    done = True
    for kind, (endpoint, sort, header, parse) in POOL_SPECS.items():
        raw = fetch_topic_pool(date_str.replace("-", ""), endpoint, sort)
        impossible = kind in ("zt", "qs") or expected.get(kind)
        if raw is None or (not raw and impossible):
            print(f"  [archive] {date_str} 的 {kind} 名单没取到，保留原有文件", file=sys.stderr)
            done = False
            continue
        write_csv_atomic(pool_path(date_str, kind), header, parse(date_str, raw))
    return done


def record_lhb(date_str):
    """龙虎榜；全部页都取到才落盘并返回 True。"""
    rows = fetch_lhb_rows(date_str)
    if not rows:
        return False
    write_csv_atomic(ARCHIVE_DIR / "lhb" / f"{date_str}.csv", LHB_HEADER, rows)
    return True


def record_lhb_seats(date_str):
    rows = fetch_lhb_seats_rows(date_str)
    if not rows:
        return False
    write_csv_atomic(ARCHIVE_DIR / "lhb_seats" / f"{date_str}.csv", LHB_SEATS_HEADER, rows)
    return True


def record_prev_zt(date_str, prev_day=None, use_live_quotes=False):
    """昨日涨停股今天的表现和当日读数。问到行情（含停牌）的不足九成五不算取全。"""
    pools = [read_pool(date_str, kind) for kind in ("zt", "zb", "dt")]
    if pools[0] is None:
        return False
    zt_rows, zb_rows, dt_rows = (rows or [] for rows in pools)
    prev_date, prev_rows = find_prev_zt_file(date_str)
    if prev_day and prev_date != prev_day:
        prev_rows = []
    wanted = [r["code"] for r in prev_rows if is_tracked(r)]
    quotes = outcome_quotes(wanted, date_str, use_live_quotes)
    outcomes, regime = compute_prev_zt_outcomes_and_regime(
        date_str, zt_rows, zb_rows, dt_rows, prev_day=prev_day, quotes=quotes,
    )
    if outcomes:
        write_csv_atomic(ARCHIVE_DIR / "prev_zt" / f"{date_str}.csv", PREV_ZT_HEADER, outcomes)
    upsert_regime_row(regime)
    return bool(outcomes) and len(quotes) >= 0.95 * len(wanted) and None not in pools


def record_m5(date_str):
    """连板股和两只指数的 5 分钟线；该有的都有才返回 True。"""
    zt_rows = read_pool(date_str, "zt")
    if zt_rows is None:
        return False
    _, prev_rows = find_prev_zt_file(date_str)
    # 昨天连板、今天停牌的没有分时，不算缺
    outcome_path = ARCHIVE_DIR / "prev_zt" / f"{date_str}.csv"
    if outcome_path.exists():
        with outcome_path.open(encoding="utf-8") as f:
            traded = {row["code"] for row in csv.DictReader(f)}
        prev_rows = [row for row in prev_rows if row["code"] in traded]
    result = record_intraday_5m(date_str, zt_rows, prev_rows)
    return bool(result) and result[1] >= m5_targets(zt_rows, prev_rows)


def record_close_day(date_str, skip_5m=False, skip_fenshi=False, use_live_quotes=False):
    """手动重录某一天的全部明细。日常运行走 repair.py。"""
    done = {"pools": record_pools(date_str)}
    if read_pool(date_str, "zt") is None:
        print(f"  [archive] {date_str} 无涨停池数据，跳过")
        return done
    done["prev_zt"] = record_prev_zt(date_str, use_live_quotes=use_live_quotes)
    done["lhb"] = record_lhb(date_str)
    done["seats"] = record_lhb_seats(date_str)
    if not skip_5m:
        done["m5"] = record_m5(date_str)
    if not skip_fenshi:
        rows = {kind: read_pool(date_str, kind) or [] for kind in ("zt", "zb", "dt")}
        _, prev_rows = find_prev_zt_file(date_str)
        record_fenshi_1m(date_str, rows["zt"], prev_rows, rows["zb"], rows["dt"])
    print(f"[archive] {date_str} " + "，".join(
        f"{name} {'取全' if ok else '没取全'}" for name, ok in done.items()))
    return done


def main():
    parser = argparse.ArgumentParser(description="A股短线情绪档案：手动重录某一天（日常补录用 repair.py）")
    parser.add_argument("--date", required=True, help="交易日 YYYY-MM-DD")
    parser.add_argument("--skip-5m", action="store_true", help="跳过 5 分钟线录制")
    parser.add_argument("--skip-fenshi", action="store_true", help="跳过 1 分钟分时图录制")
    args = parser.parse_args()
    record_close_day(args.date, skip_5m=args.skip_5m, skip_fenshi=args.skip_fenshi)
    return 0


if __name__ == "__main__":
    sys.exit(main())
