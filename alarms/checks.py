"""Checks for a set of Monitoring alarm definitions."""

from __future__ import annotations

import re
from dataclasses import dataclass

from .model import MESSAGE_FORMATS, NAMESPACES, SEVERITIES, Alarm, AlarmSet, Finding

UNKNOWN_SEVERITY = "UNKNOWN_SEVERITY"
UNKNOWN_NAMESPACE = "UNKNOWN_NAMESPACE"
NO_DESTINATIONS = "NO_DESTINATIONS"
UNKNOWN_TOPIC = "UNKNOWN_TOPIC"
ALARM_DISABLED = "ALARM_DISABLED"
MISSING_PENDING_DURATION = "MISSING_PENDING_DURATION_ON_CRITICAL"
MALFORMED_QUERY = "MALFORMED_QUERY"
NO_COMPARISON = "QUERY_WITHOUT_COMPARISON"
DUPLICATE_ALARM = "DUPLICATE_ALARM"
UNKNOWN_MESSAGE_FORMAT = "UNKNOWN_MESSAGE_FORMAT"
EMPTY_BODY = "EMPTY_NOTIFICATION_BODY"
MISSING_METRIC_COMPARTMENT = "MISSING_METRIC_COMPARTMENT"

QUERY = re.compile(r"^(?P<metric>[A-Za-z][A-Za-z0-9_.]*)\[(?P<interval>\d+[mhd])]\.(?P<statistic>[a-z_]+)\((?P<group>[^)]*)\)\s*(?P<op>>=|<=|>|<|==|!=)\s*(?P<threshold>-?\d+(\.\d+)?)$")


@dataclass(frozen=True)
class Report:
    findings: tuple[Finding, ...]

    def codes(self) -> list[str]:
        return [finding.code for finding in self.findings]

    def severity_counts(self) -> dict[str, int]:
        counts = {"critical": 0, "high": 0, "medium": 0, "low": 0}
        for finding in self.findings:
            counts[finding.severity] = counts.get(finding.severity, 0) + 1
        return counts

    @property
    def blocking(self) -> bool:
        counts = self.severity_counts()
        return counts["critical"] > 0 or counts["high"] > 0


def audit(alarm_set: AlarmSet) -> Report:
    findings: list[Finding] = []
    seen_queries: dict[tuple[str, str], str] = {}

    for alarm in alarm_set.alarms:
        findings.extend(_alarm_findings(alarm, alarm_set))
        key = (alarm.namespace, alarm.query)
        if key in seen_queries:
            findings.append(
                Finding(
                    code=DUPLICATE_ALARM,
                    severity="medium",
                    detail=f"the same {alarm.namespace} query is also used by {seen_queries[key]}, so two alarms fire for one condition",
                    subject=alarm.display_name,
                )
            )
        else:
            seen_queries[key] = alarm.display_name

    return Report(findings=tuple(findings))


def _alarm_findings(alarm: Alarm, alarm_set: AlarmSet) -> list[Finding]:
    findings: list[Finding] = []

    if alarm.severity not in SEVERITIES:
        findings.append(
            Finding(
                code=UNKNOWN_SEVERITY,
                severity="high",
                detail=f"severity {alarm.severity!r} is not one of {', '.join(SEVERITIES)}",
                subject=alarm.display_name,
            )
        )

    if alarm.namespace not in NAMESPACES:
        findings.append(
            Finding(
                code=UNKNOWN_NAMESPACE,
                severity="medium",
                detail=f"namespace {alarm.namespace!r} is not in the known metric namespace list",
                subject=alarm.display_name,
            )
        )

    if not alarm.metric_compartment_id:
        findings.append(
            Finding(
                code=MISSING_METRIC_COMPARTMENT,
                severity="high",
                detail="no metric_compartment_id, so the alarm has no metrics to evaluate",
                subject=alarm.display_name,
            )
        )

    if not alarm.destinations:
        findings.append(
            Finding(
                code=NO_DESTINATIONS,
                severity="high",
                detail="no destination topic, so a firing alarm notifies nobody",
                subject=alarm.display_name,
            )
        )
    for destination in alarm.destinations:
        if alarm_set.topic(destination) is None:
            findings.append(
                Finding(
                    code=UNKNOWN_TOPIC,
                    severity="high",
                    detail=f"destination {destination} is not one of the topics in the document",
                    subject=alarm.display_name,
                )
            )

    if not alarm.is_enabled:
        findings.append(
            Finding(
                code=ALARM_DISABLED,
                severity="medium",
                detail="the alarm is disabled, so the condition it describes is unmonitored",
                subject=alarm.display_name,
            )
        )

    if alarm.severity == "CRITICAL" and not alarm.pending_duration:
        findings.append(
            Finding(
                code=MISSING_PENDING_DURATION,
                severity="high",
                detail="a CRITICAL alarm without pending_duration pages on a single data point",
                subject=alarm.display_name,
            )
        )

    match = QUERY.match(alarm.query)
    if match is None:
        findings.append(
            Finding(
                code=MALFORMED_QUERY,
                severity="high",
                detail=(
                    "the query does not match Metric[interval].statistic() <op> threshold, "
                    f"got {alarm.query!r}"
                ),
                subject=alarm.display_name,
            )
        )
    elif not match.group("op"):
        findings.append(
            Finding(
                code=NO_COMPARISON,
                severity="high",
                detail="the query has no comparison operator, so it can never evaluate to true",
                subject=alarm.display_name,
            )
        )

    if alarm.message_format not in MESSAGE_FORMATS:
        findings.append(
            Finding(
                code=UNKNOWN_MESSAGE_FORMAT,
                severity="low",
                detail=f"message_format {alarm.message_format!r} is not one of {', '.join(MESSAGE_FORMATS)}",
                subject=alarm.display_name,
            )
        )

    if not alarm.body.strip():
        findings.append(
            Finding(
                code=EMPTY_BODY,
                severity="low",
                detail="no body, so the notification arrives with a generic message",
                subject=alarm.display_name,
            )
        )

    return findings
