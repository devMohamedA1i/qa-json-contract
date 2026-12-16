"""CLI for qa-json-contract."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import check_contract


def build_parser():
    p = argparse.ArgumentParser(
        prog="qa-json-contract", description="Match a JSON response against a contract."
    )
    p.add_argument("response", type=Path)
    p.add_argument("--contract", type=Path, required=True)
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        response = json.loads(args.response.read_text(encoding="utf-8"))
        contract = json.loads(args.contract.read_text(encoding="utf-8"))
        report = check_contract(response, contract)
        print(
            json.dumps(report, indent=2)
            if args.json
            else f"ok={report['ok']} violations={len(report['violations'])}"
        )
        return 0 if report["ok"] else 1
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
