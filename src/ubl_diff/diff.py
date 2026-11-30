"""Compare two parsed UBL documents."""
from __future__ import annotations

from dataclasses import dataclass

from .parse import HEADER_FIELDS, TOTAL_FIELDS, Document, Line


@dataclass(frozen=True)
class Finding:
    scope: str  # header, total, line
    code: str  # changed, added, removed
    target: str
    message: str

    def line(self) -> str:
        return f"{self.scope}: {self.code}: {self.target}: {self.message}"


def _fmt(value) -> str:
    if value is None:
        return "(empty)"
    return str(value)


def _index(lines: list[Line]) -> dict[str, Line]:
    out: dict[str, Line] = {}
    used: set[str] = set()
    for line in lines:
        key = line.key()
        if key in used:
            # duplicate keys: keep the first, later ones get a suffix
            n = 2
            while f"{key}#{n}" in used:
                n += 1
            key = f"{key}#{n}"
        used.add(key)
        out[key] = line
    return out


def compare(left: Document, right: Document) -> list[Finding]:
    findings: list[Finding] = []
    for attr, label in HEADER_FIELDS:
        a, b = getattr(left, attr), getattr(right, attr)
        if a != b:
            findings.append(Finding("header", "changed", label, f"{_fmt(a)} -> {_fmt(b)}"))
    for attr, label in TOTAL_FIELDS:
        a, b = getattr(left, attr), getattr(right, attr)
        if a != b:
            findings.append(Finding("total", "changed", label, f"{_fmt(a)} -> {_fmt(b)}"))
    left_i = _index(left.lines)
    right_i = _index(right.lines)
    for key, l in left_i.items():
        r = right_i.get(key)
        if r is None:
            findings.append(Finding("line", "removed", l.label(), "present only on the left"))
            continue
        parts = []
        if l.sku != r.sku:
            parts.append(f"sku {_fmt(l.sku)} -> {_fmt(r.sku)}")
        if l.name != r.name:
            parts.append(f"name {_fmt(l.name)} -> {_fmt(r.name)}")
        if l.qty != r.qty:
            parts.append(f"quantity {_fmt(l.qty)} -> {_fmt(r.qty)}")
        if l.unit != r.unit and (l.unit or r.unit):
            parts.append(f"unit {_fmt(l.unit)} -> {_fmt(r.unit)}")
        if l.price != r.price:
            parts.append(f"price {_fmt(l.price)} -> {_fmt(r.price)}")
        if l.amount != r.amount:
            parts.append(f"line amount {_fmt(l.amount)} -> {_fmt(r.amount)}")
        if parts:
            findings.append(Finding("line", "changed", l.label(), "; ".join(parts)))
    for key, r in right_i.items():
        if key not in left_i:
            findings.append(Finding("line", "added", r.label(), "present only on the right"))
    return findings
