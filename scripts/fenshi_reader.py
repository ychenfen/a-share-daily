#!/usr/bin/env python3
"""读 Releases 里的全市场 1 分钟包，顺手换算旧包里记错单位的成交量。

2026-11-30—12-28 的包里，从腾讯补的科创板股票成交量记的是股，别的都是手，
均价也跟着小了 100 倍。已发布的文件没有改动，读的时候用这里的函数就是对的；
2026-12-29 起录的包本来就对，换算不会再动它们。

    python3 scripts/fenshi_reader.py fenshi_all_2026-12-28.csv.gz 改好的.csv.gz
"""
import csv
import gzip
import itertools
import sys


def in_shares(rows):
    """这只股票的成交量是不是按股记的：成交额 ÷（量 × 收盘价）约等于 1 是股，约等于 100 是手。"""
    if not rows[0]["code"].isdigit():
        return False  # 指数的点位不是价格，不能这样判断
    volume = sum(float(row["vol"]) for row in rows)
    amount = sum(float(row["amount"]) for row in rows)
    price = float(rows[-1]["price"])
    return volume > 0 and price > 0 and amount / (volume * price) < 10


def normalize(rows):
    """一只股票一天的分钟行，成交量统一成手；按股记的重算均价，其余原样返回。"""
    if not in_shares(rows):
        return rows
    total_volume = total_amount = 0.0
    fixed = []
    for row in rows:
        shares = float(row["vol"])
        total_volume += shares
        total_amount += float(row["amount"])
        row = {**row, "vol": f"{shares / 100:.2f}".rstrip("0").rstrip(".")}
        if total_volume > 0:
            row["avg_price"] = f"{total_amount / total_volume:.3f}"
        fixed.append(row)
    return fixed


def read_day(path):
    """逐只给出 (代码, 分钟行列表)，成交量都是手。"""
    with gzip.open(path, "rt", encoding="utf-8", newline="") as stream:
        for code, group in itertools.groupby(csv.DictReader(stream), key=lambda row: row["code"]):
            yield code, normalize(list(group))


def main(argv):
    if len(argv) != 2:
        raise SystemExit(__doc__)
    source, target = argv
    count = 0
    with gzip.open(target, "wt", encoding="utf-8", newline="") as stream:
        writer = None
        for _, rows in read_day(source):
            if writer is None:
                writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
                writer.writeheader()
            writer.writerows(rows)
            count += 1
    print(f"{count} 只，写到 {target}")


if __name__ == "__main__":
    main(sys.argv[1:])
