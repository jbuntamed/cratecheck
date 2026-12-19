"""Command-line interface for cratecheck."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

from .parser import parse_collection
from .report import build_report, render_text, write_csv, write_json


def make_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Read-only health checks for a Traktor collection.nml file.")
    parser.add_argument("collection", type=Path, help="path to Traktor collection.nml")
    parser.add_argument("--check-files", action="store_true", help="check whether recorded audio paths exist locally")
    parser.add_argument("--json", metavar="PATH", help="write a full JSON report to PATH")
    parser.add_argument("--csv", metavar="PATH", help="write track metadata rows to PATH")
    parser.add_argument("--limit", type=int, default=10, help="maximum examples in the text report (default: 10)")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = make_parser()
    args = parser.parse_args(argv)
    if args.limit < 0:
        parser.error("--limit must be zero or greater")
    if not args.collection.is_file():
        parser.error(f"collection file not found: {args.collection}")
    try:
        tracks = parse_collection(args.collection)
    except (OSError, ET.ParseError) as error:
        print(f"cratecheck: could not read collection: {error}", file=sys.stderr)
        return 2
    report = build_report(tracks, check_files=args.check_files)
    print(render_text(report, limit=args.limit))
    if args.json:
        write_json(report, args.json)
        print(f"JSON report written to {args.json}")
    if args.csv:
        write_csv(tracks, args.csv)
        print(f"CSV written to {args.csv}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
