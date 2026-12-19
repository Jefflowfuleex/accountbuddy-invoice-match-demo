# QuickBooks Online CSV Fixture

Fictional, made-up test fixture for a QuickBooks Online (QBO) CSV adapter before implementing the full mapper.

## Export Layout Modeled

`sample_export.csv` models a combined QBO **Transaction Detail** CSV export containing `Purchase Order` and `Bill` line items with columns:

`Transaction Date,Transaction Type,Num,Supplier,Purchase Order,Product/Service,Qty,Rate,Currency`

In QBO multi-line exports, continuation rows of the same bill leave header columns (`Transaction Date`, `Transaction Type`, `Num`, `Supplier`) blank while populating line-level columns (`Purchase Order`, `Product/Service`, `Qty`, `Rate`, `Currency`).

## Fixture Cases

1. **Valid two-line bill (`BILL-1001`, Supplier: `Acme Supply Co`)**:
   - **Row 5 (`BILL-1001-L1`)**: Header + line 1 for `PO-2001` / `BOLT` (`50` billed vs `50` ordered).
   - **Row 6 (`BILL-1001-L2`)**: Continuation row (blank `Transaction Date`, `Transaction Type`, `Num`, `Supplier`). Inherits bill `BILL-1001` and supplier `Acme Supply Co` context, mapped to `PO-2002` / `NUT` (`40` billed vs `30` ordered, `invoice_minus_ordered: +10`).
   - Because `match.py` expects one item per case and a unique invoice ID per case, multi-line bill items are emitted with `-L1`, `-L2` suffixes in `expected.json`.
   - Because QBO bill/PO exports do not include delivery/receipt records, `delivery_order` is set to `null` (never inferred from the bill), producing `MISSING_DELIVERY_ORDER`.

2. **Ambiguous new bill (`BILL-1002`, blank `Supplier`)**:
   - **Row 7**: Starts a **new** bill (`Transaction Type = Bill`, `Num = BILL-1002`) with a blank `Supplier` cell.
   - A mapper must **not** carry over `Acme Supply Co` from `BILL-1001`. Instead, it excludes this row from `expected.json` and flags it in `expected_review.json` (`AMBIGUOUS_BLANK_SUPPLIER`).

## Handling Unsupported or Ambiguous Rows

- **Continuation rule**: Only rows with blank `Transaction Type` AND blank `Num` AND blank `Supplier` inherit the immediately preceding `Bill` header.
- **New bill with blank supplier**: Any row introducing a new `Transaction Type` or `Num` with a blank `Supplier` is quarantined for manual review (`expected_review.json`).
- **Missing delivery evidence**: Never fabricate a `delivery_order`; emit `"delivery_order": null` so `match.py` reports `MISSING_DELIVERY_ORDER`.
- **Unsupported rows** (e.g., blank `Purchase Order`, non-integer `Qty`, or non-`Bill`/`Purchase Order` transaction types): Exclude from matcher input and emit a review record with the CSV row number and reason.

## Verification

Run from the repository root:

```bash
python match.py adapters/quickbooks/expected.json --json
```
