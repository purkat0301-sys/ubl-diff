# Changelog

## 0.1.0 - 2026-12-01

- Compare two UBL Invoice or CreditNote files: header fields, tax and monetary totals, and lines.
- Lines are matched by line id, then by seller item id, then by name.
- `--format json`. Exit 1 when anything differs.
- Zero runtime dependencies. Tests and example outputs are checked on Python 3.10-3.13.
