from pathlib import Path
from ubl_diff.diff import compare
from ubl_diff.parse import load

EX = Path(__file__).resolve().parents[1] / "examples"


def test_identical():
    left = load(EX / "left.xml")
    right = load(EX / "right-same.xml")
    assert compare(left, right) == []
    assert left.doc_id == "INV-1001"
    assert left.payable is not None and str(left.payable) == "121.00"
    assert len(left.lines) == 1


def test_messy():
    findings = compare(load(EX / "left.xml"), load(EX / "right.xml"))
    scopes = {f.scope for f in findings}
    codes = {f.code for f in findings}
    targets = {f.target for f in findings}
    assert "header" in scopes and "total" in scopes and "line" in scopes
    assert "changed" in codes and "added" in codes
    assert "IssueDate" in targets
    assert "customer" in targets
    assert "PayableAmount" in targets
    assert any(f.code == "added" and "PACKING" in f.target for f in findings)
    assert any(f.code == "changed" and "WIDGET" in f.target and "quantity" in f.message for f in findings)


def test_compare_is_symmetric_for_added_removed():
    a = compare(load(EX / "left.xml"), load(EX / "right.xml"))
    b = compare(load(EX / "right.xml"), load(EX / "left.xml"))
    assert sum(1 for f in a if f.code == "added") == sum(1 for f in b if f.code == "removed")
