> **Need to see what changed between two e-invoices, line by line, before you accept a revision? Start here.**
> ubl-diff reads two UBL invoices or credit notes and lists header, total and line differences. Amounts are compared with `Decimal`. It does not send anything to a network.

<div align="center">

# ubl-diff

**What changed between these two UBL invoices?**

[![CI](https://github.com/purkat0301-sys/ubl-diff/actions/workflows/ci.yml/badge.svg)](https://github.com/purkat0301-sys/ubl-diff/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB.svg)](pyproject.toml)
[![Dependencies: 0](https://img.shields.io/badge/dependencies-0-brightgreen.svg)](pyproject.toml)

<img src="docs/messy.svg" alt="ubl-diff reporting a changed issue date, customer name, quantities, totals, and an added line" width="900">

<sub>Real output on the fictional invoices in <a href="examples">examples/</a>. Made with <a href="https://github.com/purkat0301-sys/readme-shots">readme-shots</a>.</sub>

</div>

---

## Why

A supplier may send a second UBL file after a quantity or address correction. Opening both in a text editor buries a one-line change in namespaces. ubl-diff prints the fields that differ, including lines that were added or removed. For turning a single invoice into CSV and checking its own totals, see [einvoice-csv](https://github.com/purkat0301-sys/einvoice-csv).

## Quick start

```bash
pip install git+https://github.com/purkat0301-sys/ubl-diff

ubl-diff original.xml revision.xml
ubl-diff original.xml revision.xml --format json
```

## What it compares

| Scope | Fields |
|---|---|
| Header | Document type (Invoice or CreditNote), ID, issue date, type code, currency, supplier and customer names and tax ids |
| Totals | Tax amount, line extension, tax exclusive, tax inclusive, payable |
| Lines | Matched by line id, then by seller item id, then by name. Quantity, unit, price, line amount, sku and name are compared. Added and removed lines are listed. |

Exit codes: `0` no differences, `1` one or more differences, `2` usage or read error.

## Use it in CI

```yaml
- run: pip install git+https://github.com/purkat0301-sys/ubl-diff
- run: ubl-diff expected.xml incoming.xml
```

## Limitations

- UBL 2.x Invoice and CreditNote only. UN/CEFACT CII (Factur-X / ZUGFeRD) is not read in 0.1.0.
- Tax subtotals, allowances, charges, payment means and attachments are not compared yet.
- A clean report means the compared fields agree, not that either file would pass a Peppol or EN 16931 validator.
- Tested on made-up invoices, not on a live invoice register.

## Compared with other options

A GitHub search on 2026-12-01 found UBL validators and converters, but no dedicated two-file UBL invoice diff CLI. Schema validators say whether a file is valid; ubl-diff says how two files differ.

Related: [einvoice-csv](https://github.com/purkat0301-sys/einvoice-csv), [einvoice-make](https://github.com/purkat0301-sys/einvoice-make).

## Develop

```bash
python -m pip install -r requirements-dev.txt -e .
python -m pytest
```

Dependencies are pinned in `requirements-dev.txt`, and the workflow actions are pinned to commit SHAs. Plan: [ROADMAP.md](ROADMAP.md). Changes: [CHANGELOG.md](CHANGELOG.md). How it was checked: [docs/EVAL.md](docs/EVAL.md).

## License

MIT, see [LICENSE](LICENSE).
