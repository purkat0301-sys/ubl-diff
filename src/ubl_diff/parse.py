"""Read a UBL Invoice or CreditNote into a comparable document."""
from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation
from pathlib import Path
from xml.etree import ElementTree as ET


def local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def child(el: ET.Element | None, name: str) -> ET.Element | None:
    if el is None:
        return None
    for c in el:
        if local(c.tag) == name:
            return c
    return None


def descendant(el: ET.Element | None, *path: str) -> ET.Element | None:
    cur = el
    for name in path:
        cur = child(cur, name)
        if cur is None:
            return None
    return cur


def text(el: ET.Element | None) -> str:
    if el is None or el.text is None:
        return ""
    return el.text.strip()


def money(el: ET.Element | None) -> Decimal | None:
    t = text(el)
    if t == "":
        return None
    try:
        return Decimal(t)
    except InvalidOperation:
        raise ValueError(f"not a number: {t!r}") from None


@dataclass
class Line:
    line_id: str
    sku: str
    name: str
    qty: Decimal | None
    unit: str
    price: Decimal | None
    amount: Decimal | None

    def key(self) -> str:
        if self.line_id:
            return f"id:{self.line_id}"
        if self.sku:
            return f"sku:{self.sku}"
        if self.name:
            return f"name:{self.name}"
        return "id:?"

    def label(self) -> str:
        who = self.sku or self.name or self.line_id or "?"
        return f"{self.line_id} ({who})" if self.line_id else who


@dataclass
class Document:
    path: str
    kind: str  # Invoice, CreditNote, or other root
    doc_id: str
    issue_date: str
    type_code: str
    currency: str
    supplier: str
    supplier_tax: str
    customer: str
    customer_tax: str
    tax_amount: Decimal | None
    line_extension: Decimal | None
    tax_exclusive: Decimal | None
    tax_inclusive: Decimal | None
    payable: Decimal | None
    lines: list[Line] = field(default_factory=list)


HEADER_FIELDS = (
    ("kind", "document type"),
    ("doc_id", "ID"),
    ("issue_date", "IssueDate"),
    ("type_code", "type code"),
    ("currency", "currency"),
    ("supplier", "supplier"),
    ("supplier_tax", "supplier tax id"),
    ("customer", "customer"),
    ("customer_tax", "customer tax id"),
)

TOTAL_FIELDS = (
    ("tax_amount", "TaxAmount"),
    ("line_extension", "LineExtensionAmount"),
    ("tax_exclusive", "TaxExclusiveAmount"),
    ("tax_inclusive", "TaxInclusiveAmount"),
    ("payable", "PayableAmount"),
)


def _party_name(party: ET.Element | None) -> str:
    return text(descendant(party, "PartyName", "Name")) or text(
        descendant(party, "PartyLegalEntity", "RegistrationName")
    )


def _party_tax(party: ET.Element | None) -> str:
    return text(descendant(party, "PartyTaxScheme", "CompanyID")) or text(
        descendant(party, "PartyLegalEntity", "CompanyID")
    )


def _lines(root: ET.Element, kind: str) -> list[Line]:
    tag = "InvoiceLine" if kind != "CreditNote" else "CreditNoteLine"
    qty_tag = "InvoicedQuantity" if kind != "CreditNote" else "CreditedQuantity"
    out: list[Line] = []
    for el in root:
        if local(el.tag) != tag:
            continue
        item = child(el, "Item")
        qty_el = child(el, qty_tag)
        out.append(
            Line(
                line_id=text(child(el, "ID")),
                sku=text(descendant(item, "SellersItemIdentification", "ID"))
                or text(descendant(item, "BuyersItemIdentification", "ID"))
                or text(descendant(item, "StandardItemIdentification", "ID")),
                name=text(child(item, "Name")),
                qty=money(qty_el),
                unit=(qty_el.attrib.get("unitCode") if qty_el is not None else "") or "",
                price=money(descendant(child(el, "Price"), "PriceAmount") if child(el, "Price") is not None else None),
                amount=money(child(el, "LineExtensionAmount")),
            )
        )
    return out


def load(path: Path) -> Document:
    path = Path(path)
    try:
        tree = ET.parse(path)
    except ET.ParseError as e:
        raise ValueError(f"{path}: not well-formed XML ({e})") from e
    root = tree.getroot()
    kind = local(root.tag)
    if kind not in {"Invoice", "CreditNote"}:
        raise ValueError(f"{path}: root is {kind}, expected Invoice or CreditNote")
    supplier = descendant(root, "AccountingSupplierParty", "Party")
    customer = descendant(root, "AccountingCustomerParty", "Party")
    totals = child(root, "LegalMonetaryTotal")
    tax = child(root, "TaxTotal")
    return Document(
        path=str(path),
        kind=kind,
        doc_id=text(child(root, "ID")),
        issue_date=text(child(root, "IssueDate")),
        type_code=text(child(root, "InvoiceTypeCode")) or text(child(root, "CreditNoteTypeCode")),
        currency=text(child(root, "DocumentCurrencyCode")),
        supplier=_party_name(supplier),
        supplier_tax=_party_tax(supplier),
        customer=_party_name(customer),
        customer_tax=_party_tax(customer),
        tax_amount=money(child(tax, "TaxAmount") if tax is not None else None),
        line_extension=money(child(totals, "LineExtensionAmount") if totals is not None else None),
        tax_exclusive=money(child(totals, "TaxExclusiveAmount") if totals is not None else None),
        tax_inclusive=money(child(totals, "TaxInclusiveAmount") if totals is not None else None),
        payable=money(child(totals, "PayableAmount") if totals is not None else None),
        lines=_lines(root, kind),
    )
