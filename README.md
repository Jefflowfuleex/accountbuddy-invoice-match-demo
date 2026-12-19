# AccountBuddy Invoice Match Demo

**Billed for 100 units, received 80?** This free, open-source demo compares a supplier invoice, purchase order (PO) and delivery order (DO). See the 20-unit gap and its value offline.

**[Try the offline calculator](calculator.html)** · [Run the Python example](#run-the-python-example) · [Make a first contribution](#make-a-first-contribution)

Open `calculator.html` on GitHub and choose **Download raw file**. Open the saved file in your browser and select **Try a sample**. No login, installation or upload.

<img src="./assets/accountbuddy-invoice-match-demo.svg" alt="AccountBuddy Invoice Match Demo. Match invoices with purchase and delivery orders offline. Open source · MIT. No login. The sample invoice and purchase order each show 100 units. The delivery order shows 80." width="820">

## Check the sample result

| Item | Ordered | Received | Billed | Bill − received | Finding |
| --- | ---: | ---: | ---: | ---: | --- |
| CLIP | 24 | 24 | 24 | 0.00 | Match |
| TILE | 100 | 80 | 100 | +70.00 | Quantity |
| CORD | 16 | Unknown | 16 | Unknown | Missing DO |

For TILE, 20 units × SGD 3.50 = **SGD +70.00**. The calculator shows **SGD 0.00** for invoice less ordered value and **2 of 3** items to check. Only CLIP and TILE have all three documents, so CORD stays out of both totals. A missing delivery record leaves the quantity unknown. A record of zero means zero.

The calculator flags quantity and unit rate differences. It values receipts and orders at the PO rate. Use one currency per batch. Exclude tax, discounts and freight. **A match never authorizes payment.**

### Try a fictional CSV

Download one file below and load it with **Choose CSV files**. Each contains all three document types and gives the same totals as the built-in sample.

[Xero](samples/xero.csv) · [SQL Accounting](samples/sql.csv) · [AutoCount](samples/autocount.csv) · [QuickBooks](samples/quickbooks.csv)

These examples illustrate column mappings. Export layouts vary, and the demo has no live accounting integrations. For separate files, select `PO.csv`, `DO.csv` and `Invoice.csv` together. See the [calculator guide](CALCULATOR.md) and [CSV field notes](samples/README.md).

## Run the Python example

Download the repository and run this from its root with Python 3.10 or newer. Use `python3` if needed. The script uses the standard library and makes no network calls.

```sh
python match.py
```

The three cases in [sample.json](sample.json) return `MATCH`, `QUANTITY_MISMATCH` and `MISSING_DELIVERY_ORDER`. Here’s the second result.

```text
QUANTITY_MISMATCH  |  TILE
  Ordered    100 units  [PO-B]
  Invoiced   100 units  [INV-B]
  Received   80 units  [DO-B]
  Invoice minus ordered    +0
  Invoice minus received   +20
```

Copy `sample.json` to `example.json`. In the TILE case, change only the delivery order’s `units` from 80 to 100 and run the command below. The second result becomes `MATCH` with both differences equal to zero.

```sh
python match.py example.json --json
```

<details>
<summary>JSON input rules, output and exit codes</summary>

Use fictional examples only. Each entry in the JSON list represents one item on one purchase order.

- Supply `purchase_order` and `invoice`. Omit `delivery_order` or use `null` when it’s missing.
- Each document needs `id`, `item` and `units`. The invoice and delivery order also carry `po`, which must equal the PO ID. Item codes must agree.
- IDs and item codes are case-sensitive. Use 1–40 ASCII letters, digits, underscores or hyphens. Invoice IDs must be unique in the file.
- Use whole units up to 999,999,999. Order and invoice quantities start at one. Received quantities may start at zero.

The JSON output lists each status, its document records under `evidence` and two signed differences. Positive means more units were billed than recorded on the comparison document. Negative means fewer. Missing evidence and its corresponding difference appear as `null`.

The Python matcher checks quantities only. It cannot verify prices, taxes, multiple deliveries or document authenticity. A valid batch exits with code `0`, even when review is needed. Invalid input exits with code `2` and prints an error without a partial report.

</details>

## Explore the QuickBooks Online fixture

The [fictional export](adapters/quickbooks/sample_export.csv) models a two-line bill and a second bill with a blank supplier. The [fixture guide](adapters/quickbooks/README.md) explains how a future mapper should handle each row. You can run the [expected matcher input](adapters/quickbooks/expected.json) today.

```sh
python match.py adapters/quickbooks/expected.json --json
```

Both lines of `BILL-1001` return `MISSING_DELIVERY_ORDER`. BOLT has 50 billed and 50 ordered. NUT has 40 billed and 30 ordered, so `invoice_minus_ordered` is `10`. Both received differences are `null`.

Row 7 starts `BILL-1002`. Its supplier is blank, so the [expected review record](adapters/quickbooks/expected_review.json) flags `AMBIGUOUS_BLANK_SUPPLIER`. A mapper must never copy the previous bill’s supplier into a new bill.

## Make a first contribution

Pick one issue and add a small, reproducible example. A pull request with fictional data and expected results is welcome before the full mapper is ready.

| Open issue | A useful first change |
| --- | --- |
| [#1 · Xero](https://github.com/Jefflowfuleex/accountbuddy-invoice-match-demo/issues/1) | Add a bill and PO for 100 units plus a separate delivery for 80 in `adapters/xero/`. Show the +20 mismatch. |
| [#2 · SQL Accounting or AutoCount](https://github.com/Jefflowfuleex/accountbuddy-invoice-match-demo/issues/2) | Pick one format in `adapters/sql-autocount/`. Show identical quantities with tax-inclusive and tax-exclusive amounts. Both should return `MATCH`. |
| [#3 · QuickBooks Online](https://github.com/Jefflowfuleex/accountbuddy-invoice-match-demo/issues/3) | In `adapters/quickbooks/`, test that row 7 goes to review and the two valid bill lines keep their distinct IDs. |

1. Use fictional data only. Never share customer or supplier exports, personal information or credentials. Keep mappers offline and use only the Python standard library.
2. Include the CSV and expected JSON or reference the existing files. Explain ambiguous rows. Paste the command, expected result and actual output in your pull request.
3. Target the `demo` branch. For a partial contribution, write `Refs #1`, `Refs #2` or `Refs #3` so the mapper issue stays open.

Run the Python tests from the repository root. The calculator tests use Node.js 20 or newer.

```sh
python -B -m unittest -v
node --test test-calculator.mjs
```

## License

[MIT](LICENSE)

## Managed services

Prefer help with accounts payable? AccountBuddy’s AP Assistant starts at S$299/month. [Explore managed services and request a quote at AccountBuddy.sg](https://accountbuddy.sg/).
