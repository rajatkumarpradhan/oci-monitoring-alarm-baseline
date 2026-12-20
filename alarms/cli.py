"""Command line entry point: ``python -m alarms.cli samples/alarms.json``."""

from __future__ import annotations

import argparse
import json
import sys

from .checks import audit
from .model import AlarmError, load_alarm_set

EXIT_OK = 0
EXIT_FINDINGS = 1
EXIT_USAGE = 2


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="alarm-audit",
        description="Validate OCI Monitoring alarm definitions.",
    )
    parser.add_argument("document", help="alarm set JSON")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        alarm_set = load_alarm_set(args.document)
    except AlarmError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return EXIT_USAGE

    report = audit(alarm_set)
    counts = report.severity_counts()

    if args.format == "json":
        print(
            json.dumps(
                {
                    "alarms": len(alarm_set.alarms),
                    "enabled": sum(1 for alarm in alarm_set.alarms if alarm.is_enabled),
                    "findings": [
                        {"code": finding.code, "severity": finding.severity, "subject": finding.subject, "detail": finding.detail}
                        for finding in report.findings
                    ],
                    "severity": counts,
                    "blocking": report.blocking,
                },
                indent=2,
                sort_keys=True,
            )
        )
    else:
        print(f"alarms              {len(alarm_set.alarms)}")
        print(f"enabled             {sum(1 for alarm in alarm_set.alarms if alarm.is_enabled)}")
        print(
            f"findings            {len(report.findings)} "
            f"(critical {counts['critical']}, high {counts['high']}, medium {counts['medium']}, low {counts['low']})"
        )
        print("")
        for finding in report.findings:
            print(f"[{finding.severity:>8}] {finding.code:<32} {finding.subject:<28} {finding.detail}")

    return EXIT_FINDINGS if report.blocking else EXIT_OK


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
