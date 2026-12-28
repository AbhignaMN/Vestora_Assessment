# Transaction Analyzer

Reads transaction data from `transactions.csv`, matches sales against purchases
using FIFO, and reports remaining holdings and realized gains.

## Files

- `transactions.csv` — input data with `txn_id`, `investor`, `date`, `type`,
  `units`, and `price` columns.
- `2.py` — prints duplicate and rejected-sale counts, total realized gain, and
  the investor with the highest remaining cost.
- `endp.py` — serves an API and a small browser page for looking up investor
  holdings.

## Run the web app

Install the web dependencies:

```powershell
python -m pip install fastapi uvicorn
```

Start the app from this folder:

```powershell
python -m uvicorn endp:app --reload
```

Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/), choose an investor, and
click **Show**. The page displays remaining units, remaining cost, and realized
gain.

The JSON endpoint is `GET /transactions?investor=INV-B`. For example:

```json
{
  "units": "375",
  "cost": "19802.40",
  "gain": "1955.90"
}
```

An unknown investor returns HTTP 404.

## Screenshots

### Investor listing

![Investor dropdown listing](https://raw.githubusercontent.com/AbhignaMN/Vestora_Assessment/main/INVESTOR%20LISTING.png)

### INV-B results

![INV-B transaction results](https://raw.githubusercontent.com/AbhignaMN/Vestora_Assessment/main/INV-B%20RESULTS.png)

### INV-D results

![INV-D transaction results](https://raw.githubusercontent.com/AbhignaMN/Vestora_Assessment/main/INV-D%20RESULTS.png)

## Run the command-line report

```powershell
python 2.py
```

Both programs read `transactions.csv` from the same folder as the Python file.
