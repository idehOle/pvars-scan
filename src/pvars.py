"""pvars - report template variables used across prompt files."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from scanner import read_declarations, scan_paths, summarize

EXIT_OK = 0
EXIT_FINDINGS = 1
EXIT_USAGE = 2


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pvars",
        description="List template variables in prompt files and flag drift.",
    )
    parser.add_argument("paths", nargs="+", help="prompt files or directories")
    parser.add_argument(
        "--declared",
        metavar="FILE",
        help="file with one declared variable name per line",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="exit 1 when unused or undeclared names exist",
    )
    parser.add_argument("--json", action="store_true", help="emit machine readable output")
    parser.add_argument("--quiet", action="store_true", help="suppress per-occurrence lines")
    return parser


def format_text(summary: dict) -> str:
    used = ", ".join(summary["used"]) or "-"
    declared = ", ".join(summary["declared"]) or "-"
    lines = [
        f"used ({len(summary['used'])}): {used}",
        f"declared ({len(summary['declared'])}): {declared}",
    ]
    if summary["unused"]:
        lines.append(f"unused ({len(summary['unused'])}): {', '.join(summary['unused'])}")
    if summary["undeclared"]:
        lines.append(
            f"undeclared ({len(summary['undeclared'])}): {', '.join(summary['undeclared'])}"
        )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    missing = [p for p in args.paths if not Path(p).exists()]
    if missing:
        print(f"pvars: no such path: {missing[0]}", file=sys.stderr)
        return EXIT_USAGE

    declared = read_declarations(args.declared)
    variables = scan_paths(args.paths)
    summary = summarize(variables, declared)

    if args.json:
        payload = dict(summary)
        payload["variables"] = [v.as_dict() for v in variables]
        print(json.dumps(payload, indent=2, sort_keys=True))
    else:
        if not args.quiet:
            for var in variables:
                print(f"{var.path}:{var.line}: {var.name} ({var.syntax})")
            if variables:
                print()
        print(format_text(summary))

    if args.strict and (summary["unused"] or summary["undeclared"]):
        return EXIT_FINDINGS
    return EXIT_OK


if __name__ == "__main__":
    raise SystemExit(main())
