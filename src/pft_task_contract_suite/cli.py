"""CLI for the Post Fiat contract prototype."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .compat import check_lifecycle_compatibility
from .demo import run_demo
from .schemas import known_families
from .validator import load_payload, validate_payload_file


def build_parser() -> argparse.ArgumentParser:
    """Build the CLI argument parser."""
    parser = argparse.ArgumentParser(prog="pft-contract")
    subparsers = parser.add_subparsers(dest="command", required=True)

    validate_parser = subparsers.add_parser("validate", help="Validate a payload against a schema.")
    validate_parser.add_argument("family", choices=known_families())
    validate_parser.add_argument("payload", type=Path)

    compat_parser = subparsers.add_parser(
        "compat", help="Check end-to-end lifecycle compatibility across four payloads."
    )
    compat_parser.add_argument("task_issuance", type=Path)
    compat_parser.add_argument("node_capability_declaration", type=Path)
    compat_parser.add_argument("deliverable_manifest", type=Path)
    compat_parser.add_argument("verification_verdict", type=Path)

    demo_parser = subparsers.add_parser("demo", help="Run the bundled lifecycle demos.")
    demo_parser.add_argument("mode", choices=["pass", "fail", "all"])
    return parser


def main() -> int:
    """CLI entry point."""
    args = build_parser().parse_args()

    if args.command == "validate":
        ok, errors = validate_payload_file(args.payload, args.family)
        print(json.dumps({"ok": ok, "family": args.family, "errors": errors}, indent=2))
        return 0 if ok else 1

    if args.command == "compat":
        report = check_lifecycle_compatibility(
            load_payload(args.task_issuance),
            load_payload(args.node_capability_declaration),
            load_payload(args.deliverable_manifest),
            load_payload(args.verification_verdict),
        )
        print(json.dumps({"ok": report.ok, "checks": report.checks, "errors": report.errors}, indent=2))
        return 0 if report.ok else 1

    if args.command == "demo":
        if args.mode == "all":
            result = {
                "pass": run_demo("pass").__dict__,
                "fail": run_demo("fail").__dict__,
            }
        else:
            result = run_demo(args.mode).__dict__
        print(json.dumps(result, indent=2))
        return 0

    raise RuntimeError(f"Unhandled command: {args.command}")


if __name__ == "__main__":
    raise SystemExit(main())
