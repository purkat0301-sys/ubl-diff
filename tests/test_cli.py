import json
from pathlib import Path
from ubl_diff.cli import main

EX = Path(__file__).resolve().parents[1] / "examples"


def test_identical():
    assert main([str(EX / "left.xml"), str(EX / "right-same.xml")]) == 0


def test_messy(capsys):
    assert main([str(EX / "left.xml"), str(EX / "right.xml"), "--format", "json"]) == 1
    data = json.loads(capsys.readouterr().out)
    assert data["summary"]["findings"] >= 3
    assert data["summary"]["added"] == 1


def test_missing():
    assert main(["/no/left.xml", str(EX / "right.xml")]) == 2
