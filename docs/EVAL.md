# How ubl-diff was checked

The example files are short, made-up UBL 2.1 invoices. They are not submitted to a Peppol or EN 16931 validator as part of this check; the question here is whether two documents are compared correctly, not whether each document would be accepted by a scheme.

- Comparing `examples/left.xml` with `examples/right-same.xml` (byte-for-byte the same invoice) produces no findings. CI requires a clean report.
- `examples/right.xml` changes the issue date, the customer name, the quantity and line amount of WIDGET-A, the tax and payable totals, and adds a PACKING line. The unit tests require each of those differences to appear, and CI diffs the full output.
- Swapping left and right turns `added` into `removed` with the same counts.
- Amounts are read and compared as `Decimal`.

This is not a test against a live invoice register.
