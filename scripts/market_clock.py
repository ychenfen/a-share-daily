#!/usr/bin/env python3
"""按行情自带的时间判断“现在该写什么”。

GitHub 的免费定时任务会迟到：2026 年 12 月实测，五个定时器的中位延迟是
5 到 9 小时，个别超过 12 小时。以前按“哪个定时器叫醒的”决定写什么，
结果前一天的收盘、夜间任务醒在 2026-12-08、10、11、14、16 的盘中，把盘中的数当成收盘写进了日表。

所以这里只认两样东西：行情自带的时间，和真实的北京时间。
"""

from datetime import datetime, time, timedelta

PRE_OPEN = time(9, 15)      # 集合竞价开始，之前的信号才算“盘前”
MATCHED = time(9, 25)       # 开盘价撮合出来之前，指数点位没有意义
US_CLOSE = time(5, 0)       # 美股冬令时收盘；更早只能算“夜间”，不能叫外围收盘
MIDDAY = time(11, 30)
CLOSE = time(15, 0)
EVENING = time(18, 0)
FEED_RESET = time(8, 45)    # 东财的涨跌家数、板块排行大约这之后换成新一天


def parse_quote_time(raw):
    """20261228161402 -> datetime；认不出来返回 None。"""
    digits = "".join(ch for ch in str(raw or "") if ch.isdigit())[:14]
    if len(digits) < 14:
        return None
    try:
        return datetime.strptime(digits, "%Y%m%d%H%M%S")
    except ValueError:
        return None


def naive(moment):
    """统一成不带时区的北京时间，方便和行情时间直接比较。"""
    return moment.replace(tzinfo=None)


def phase(now, quote_dt):
    """final：行情停在某个交易日收盘之后，可以写那一天的日表。
    live：今天正在交易，只能写盘中观察。
    preopen：今天的行情刚清零，什么都不写。
    unknown：行情时间不对（没有、在未来、或停在过去某天盘中），什么都不写。
    """
    if quote_dt is None or quote_dt.date() > now.date():
        return "unknown"
    if quote_dt.time() >= CLOSE:
        return "final"
    if quote_dt.date() < now.date():
        return "unknown"
    return "preopen" if quote_dt.time() < MATCHED else "live"


def slot_for(now, quote_dt):
    """时段名只由真实时刻决定。"""
    state = phase(now, quote_dt)
    if state == "live":
        return "open" if now.time() < MIDDAY else "midday"
    if state == "final" and quote_dt.date() == now.date():
        return "close" if now.time() < EVENING else "night"
    return "overnight" if US_CLOSE <= now.time() < PRE_OPEN else "night"


def live_fields_match(now, final_date):
    """涨跌家数、板块排行只有“此刻”的值。确认它们还停在 final_date，才能写进那天。"""
    if now.date() == final_date:
        return now.time() >= CLOSE
    if now.date() < final_date:
        return False
    # 周六、周日全天都还是周五的数；工作日早上换数之前也还是前一天的
    days = (now.date() - final_date).days
    crossed_weekday = any(
        (final_date + timedelta(days=i)).weekday() < 5 for i in range(1, days)
    )
    if crossed_weekday:
        return False
    return now.weekday() >= 5 or now.time() < FEED_RESET


def planned_beijing(cron):
    """“10 7 * * *”（UTC）-> “15:10”（北京时间）；不是定时触发就返回空串。"""
    parts = str(cron or "").split()
    if len(parts) != 5 or not (parts[0].isdigit() and parts[1].isdigit()):
        return ""
    return f"{(int(parts[1]) + 8) % 24:02d}:{int(parts[0]):02d}"


def delay_minutes(now, planned):
    """比计划晚了多少分钟（按最近一次计划时刻算，最多 24 小时）。"""
    if not planned:
        return None
    hour, minute = (int(part) for part in planned.split(":"))
    return ((now.hour - hour) * 60 + now.minute - minute) % 1440
