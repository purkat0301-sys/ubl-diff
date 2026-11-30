"""Command line for ubl-diff."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .diff import compare
from .parse import load


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        prog="ubl-diff",
        description="Compare two UBL invoices or credit notes and list header, line and total differences.",
    )
    p.add_argument("--version", action="version", version=f"ubl-diff {__version__}")
    p.add_argument("left")
    p.add_argument("right")
    p.add_argument("--format", choices=("text", "json"), default="text")
    a = p.parse_args(argv)
    try:
        left = load(Path(a.left))
        right = load(Path(a.right))
        findings = compare(left, right)
    except (OSError, ValueError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    added = sum(1 for f in findings if f.code == "added")
    removed = sum(1 for f in findings if f.code == "removed")
    changed = sum(1 for f in findings if f.code == "changed")
    if a.format == "json":
        json.dump(
            {
                "summary": {"changed": changed, "added": added, "removed": removed, "findings": len(findings)},
                "findings": [f.__dict__ for f in findings],
            },
            sys.stdout,
            indent=2,
            default=str,
        )
        sys.stdout.write("\n")
    else:
        print(f"{len(findings)} difference(s): {changed} changed, {added} added, {removed} removed")
        for f in findings:
            print(f"  {f.line()}")
    return 1 if findings else 0
