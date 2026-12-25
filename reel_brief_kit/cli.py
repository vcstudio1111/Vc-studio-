"""Command-line interface for Reel Brief Kit."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .core import Brief, BriefError, build_plan, render_markdown


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="reel-brief-kit",
        description="Turn a short JSON brief into a shot list, caption, "
        "pinned comment, and client reply for a short-form video.",
    )
    parser.add_argument(
        "brief",
        help="Path to a JSON brief file, or '-' to read from standard input.",
    )
    parser.add_argument(
        "--format",
        choices=("markdown", "json"),
        default="markdown",
        help="Output format (default: markdown).",
    )
    parser.add_argument(
        "--output",
        "-o",
        help="Write output to this file instead of standard output.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        raw = sys.stdin.read() if args.brief == "-" else Path(args.brief).read_text(encoding="utf-8")
        plan = build_plan(Brief.from_dict(json.loads(raw)))
    except FileNotFoundError:
        print(f"error: brief file not found: {args.brief}", file=sys.stderr)
        return 2
    except json.JSONDecodeError as exc:
        print(f"error: brief is not valid JSON: {exc}", file=sys.stderr)
        return 2
    except BriefError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    output = (
        json.dumps(plan, ensure_ascii=False, indent=2) + "\n"
        if args.format == "json"
        else render_markdown(plan)
    )
    if args.output:
        Path(args.output).write_text(output, encoding="utf-8")
    else:
        sys.stdout.write(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
