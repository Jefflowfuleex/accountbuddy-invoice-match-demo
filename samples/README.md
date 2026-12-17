# Three-way CSV examples

These illustrative mappings use invented codes and amounts. They are not native import templates or tested product integrations. Export layouts vary. Map the relevant columns from your system before comparing. Each sample contains all three document types, so try one file at a time.

| File | Example item field | Unit rate field |
| --- | --- | --- |
| [Xero](xero.csv) | InventoryItemCode | UnitAmount |
| [SQL Account](sql.csv) | ItemCode | UnitPrice |
| [AutoCount](autocount.csv) | Item Code | Unit Price |
| [QuickBooks](quickbooks.csv) | Product/Service | Rate |

CLIP matches. TILE bills 100 units when only 80 were received, a difference of 20 × 3.50 = **+70.00**. CORD has no delivery order, so its received value is unknown. Only the two complete items contribute to the totals. Invoice less order is 0.00 for those items.

Use positive whole quantities (zero is valid for a delivery), one currency with two decimal places, and pre-tax rates. One row per document type, document ID, PO and item. Aggregate repeat items in the same document first. Split deliveries or invoices use distinct document IDs. Keys are case-sensitive. Each purchase order number must identify a single order across the batch. The calculator cannot infer currency conversions, payment status, taxes, supplier identity or authenticity.
