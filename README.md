# AccountBuddy Invoice Match Demo

<img src="./assets/accountbuddy-invoice-match-demo.svg" alt="AccountBuddy Invoice Match Demo. Match invoices with purchase and delivery orders offline. Open source · MIT. No login. The sample invoice and purchase order each show 100 units. The delivery order shows 80." width="820">

Free and open source. Run three-way matching on supplier invoices, purchase orders and delivery orders.

An invoice lists 100 units. The purchase order also lists 100. The delivery order records 80. The demo shows the 20-unit difference and the three document IDs behind it.

## Try it locally

Use Python 3.10 or newer. Download the files together, open a terminal in their folder and run the command below. No login, API key, upload or package installation is required.

```sh
python match.py
```

On systems where Python is called `python3`, use that command instead of `python`. The default input is [sample.json](sample.json). All three examples are fictional.

| Item | Purchase order | Invoice | Delivery order | Invoice minus received | Result |
| --- | --- | --- | --- | --- | --- |
| CLIP | PO-A · 24 | INV-A · 24 | DO-A · 24 | 0 | Match |
| TILE | PO-B · 100 | INV-B · 100 | DO-B · 80 | +20 | Quantity mismatch |
| CORD | PO-C · 16 | INV-C · 16 | Missing | Unknown | Missing delivery order |

The second case prints this evidence.

```text
QUANTITY_MISMATCH  |  TILE
  Ordered    100 units  [PO-B]
  Invoiced   100 units  [INV-B]
  Received   80 units  [DO-B]
  Invoice minus ordered    +0
  Invoice minus received   +20
```

A positive difference means more units were invoiced than the comparison document records. A negative difference means fewer. A missing delivery order leaves received units unknown. A delivery order that explicitly records zero counts as evidence of zero units.

## Try a different quantity

Copy `sample.json` to `example.json`. In the TILE case change only the delivery order's `units` from 80 to 100. Run the command below. The second case now returns `MATCH` and both differences are zero.

```sh
python match.py example.json --json
```

The output is a JSON list. Each result includes the three document records under `evidence`, the status, and two signed differences. Missing evidence and the corresponding difference appear as `null`.

## Input and scope

Each list entry represents one item on one purchase order. Use fictional examples only.

- Supply `purchase_order` and `invoice`. Omit `delivery_order` or use `null` if it is missing.
- Each document has `id`, `item` and `units`. The invoice and delivery order also carry `po`, which must equal the purchase order ID. All item codes must agree.
- IDs and item codes are case-sensitive. Use 1–40 letters from A to Z, digits, underscores or hyphens. Lowercase letters are allowed. Invoice IDs must be unique in a file.
- Use whole units up to 999,999,999. Order and invoice quantities start at one. Received quantities may start at zero.

The tool compares quantities only. It does not check prices, taxes, multiple deliveries or document authenticity. A match never authorizes payment. The program reads a local file and writes results to the terminal. It makes no network calls.

A valid batch exits with code `0`, including cases needing review. Invalid input exits with code `2` and prints an error without a partial report.

## Run the tests

```sh
python -B -m unittest -v
```

## License

[MIT](LICENSE)

## Managed services

Prefer us to handle your AP work? AccountBuddy’s AP Assistant starts at S$299/month. Explore managed services and request a quote at AccountBuddy.sg (https://accountbuddy.sg/).
