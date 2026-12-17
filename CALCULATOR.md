# AccountBuddy · Check CSV files offline

Download [calculator.html](calculator.html) using **Download raw file**, then open the saved file in your browser. Disconnect first if you like. No installation, server, file uploads or saved history. The footer link opens the AccountBuddy site only if you choose it.

1. Click **Try a sample** or drop any one of the [four fictional CSV examples](samples/README.md).
2. For separate documents, select PO.csv, DO.csv and Invoice.csv together. See the column guide inside the calculator. Each new selection replaces the current batch.
3. Review quantity and unit rate differences per item. The invoice amount is the sum of billed quantities times their individual unit rates. The two comparisons subtract received or ordered quantities valued at the PO rate. Totals include complete items only.
4. Clear results or close the tab. Never share supplier data in issues or pull requests.

For contributor tests, use Node 20+ and run `node --test test-calculator.mjs`. Only the tests require Node.
