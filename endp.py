import csv
from collections import defaultdict, deque
from decimal import Decimal
from html import escape
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse

app = FastAPI()
CSV_FILE = Path(__file__).with_name("transactions.csv")


def report():
    rows = {}
    with open(CSV_FILE, newline="", encoding="utf-8-sig") as file:
        for row in csv.DictReader(file):
            rows.setdefault(row["txn_id"], row)

    lots, gains = defaultdict(deque), defaultdict(Decimal)
    for row in sorted(rows.values(), key=lambda r: (r["investor"], r["date"], r["txn_id"])):
        investor, units, price = row["investor"], Decimal(row["units"]), Decimal(row["price"])
        kind = row["type"].strip().upper()
        queue = lots[investor]
        if kind == "BUY":
            queue.append([units, price])
        elif kind == "SELL":
            if units <= sum((lot[0] for lot in queue), Decimal("0")):
                while units:
                    lot = queue[0]
                    matched = min(units, lot[0])
                    gains[investor] += (price - lot[1]) * matched
                    units, lot[0] = units - matched, lot[0] - matched
                    if not lot[0]:
                        queue.popleft()
        else:
            raise ValueError(f"Unknown transaction type {kind!r}")

    return {
        investor: {
            "units": str(sum((u for u, _ in queue), Decimal("0"))),
            "cost": f'{sum((u * p for u, p in queue), Decimal("0")):.2f}',
            "gain": f"{gains[investor]:.2f}",
        }
        for investor, queue in lots.items()
    }


@app.get("/transactions")
def get_transactions(investor: str):
    data = report()
    if investor not in data:
        raise HTTPException(404, "Investor not found")
    return data[investor]


@app.get("/", response_class=HTMLResponse)
def page():
    options = "".join(f"<option>{escape(name)}</option>" for name in report())
    return f"""<select id="investor">{options}</select>
<button onclick="show()">Show</button><pre id="result"></pre>
<script>
async function show() {{
  const name = document.getElementById('investor').value;
  const response = await fetch('/transactions?investor=' + encodeURIComponent(name));
  document.getElementById('result').textContent = JSON.stringify(await response.json(), null, 2);
}}
</script>"""
