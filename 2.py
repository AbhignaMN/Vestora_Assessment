import csv
from collections import defaultdict, deque
from decimal import Decimal
from pathlib import Path


def process_transactions(filename):
    rows, duplicates = {}, 0
    with open(filename, newline="", encoding="utf-8-sig") as file:
        for row in csv.DictReader(file):
            if row["txn_id"] in rows:
                duplicates += 1
            else:
                rows[row["txn_id"]] = row

    lots, rejected, gain = defaultdict(deque), 0, Decimal("0")
    for row in sorted(rows.values(), key=lambda r: (r["investor"], r["date"], r["txn_id"])):
        investor, kind = row["investor"], row["type"].strip().upper()
        units, price = Decimal(row["units"]), Decimal(row["price"])
        if units <= 0:
            raise ValueError(f"{row['txn_id']} must have positive units")
        if kind == "BUY":
            lots[investor].append([units, price])
        elif kind == "SELL":
            queue = lots[investor]
            if units > sum(lot[0] for lot in queue):
                rejected += 1
                continue
            while units:
                lot = queue[0]
                matched = min(units, lot[0])
                gain += (price - lot[1]) * matched
                units, lot[0] = units - matched, lot[0] - matched
                if not lot[0]:
                    queue.popleft()
        else:
            raise ValueError(f"{row['txn_id']} has unknown type {kind!r}")

    remaining = {
        i: (sum(u for u, _ in q), sum(u * p for u, p in q))
        for i, q in lots.items()
    }
    return duplicates, rejected, gain, remaining


def main():
    duplicates, rejected, gain, remaining = process_transactions(
        Path(__file__).with_name("transactions.csv")
    )
    print(f"1. Repeated rows: {duplicates}; sales rejected: {rejected}")
    print(f"2. Total gain on units sold: {gain:.2f}")
    if remaining:
        investor = max(remaining, key=lambda i: remaining[i][1])
        print(f"3. Highest remaining cost: {investor} ({remaining[investor][1]:.2f})")


if __name__ == "__main__":
    main()
