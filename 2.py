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

                

    lots, rejected, gain = defaultdict(deque), [], Decimal("0")
    for row in sorted(rows.values(), key=lambda r: (r["investor"], r["date"], r["txn_id"])):
        investor, kind = row["investor"], row["type"].strip().upper()
        units, price = Decimal(row["units"]), Decimal(row["price"])
        if units <= 0:
            raise ValueError(f"{row['txn_id']} must have positive units")
        if kind == "BUY":
            lots[investor].append([units, price])
            continue
        if kind != "SELL":
            raise ValueError(f"{row['txn_id']} has unknown type {kind!r}")

        queue = lots[investor]
        if units > sum((lot[0] for lot in queue), Decimal("0")):
            rejected.append(row["txn_id"])
            continue
        while units:
            lot = queue[0]
            matched = min(units, lot[0])
            gain += (price - lot[1]) * matched
            units, lot[0] = units - matched, lot[0] - matched
            if not lot[0]:
                queue.popleft()

    remaining = {
        investor: {
            "units": sum((u for u, _ in queue), Decimal("0")),
            "cost": sum((u * p for u, p in queue), Decimal("0")),
        }
        for investor, queue in lots.items()
    }
    return duplicates, rejected, gain, remaining


def main():
    duplicates, rejected, gain, remaining = process_transactions(
        Path(__file__).with_name("transactions.csv")
    )
    print(f"1. Repeated rows: {duplicates}; sales rejected: {len(rejected)}")
    print(f"2. Total gain on units sold: {gain:.2f}")
    if remaining:
        investor = max(remaining, key=lambda i: remaining[i]["cost"])
        print(
            f"3. Highest remaining cost: {investor} "
            f"({remaining[investor]['cost']:.2f})"
        )


if __name__ == "__main__":
    main()
