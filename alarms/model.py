"""Alarm definitions and the notification topics they publish to."""

from __future__ import annotations

import json
from collections.abc import Mapping as MappingABC
from dataclasses import dataclass, field
from pathlib import Path

SEVERITIES = ("CRITICAL", "ERROR", "WARNING", "INFO")
MESSAGE_FORMATS = ("ONS_RAW_MESSAGE", "ONS_OPTIMIZED_MESSAGE")
NAMESPACES = (
    "oci_computeagent",
    "oci_compute_infrastructure_health",
    "oci_blockstore",
    "oci_objectstorage",
    "oci_vcn",
    "oci_lbaas",
    "oci_database",
    "oci_autonomous_database",
    "oci_filestorage",
    "oci_nosql",
    "oci_streaming",
    "oci_functions",
    "oci_dataflow",
)


class AlarmError(ValueError):
    """Raised when the alarm document cannot be read."""


@dataclass(frozen=True)
class Alarm:
    display_name: str
    namespace: str
    query: str
    severity: str
    metric_compartment_id: str
    destinations: tuple[str, ...] = ()
    is_enabled: bool = True
    pending_duration: str = ""
    message_format: str = "ONS_OPTIMIZED_MESSAGE"
    body: str = ""

    @classmethod
    def from_dict(cls, raw: object) -> "Alarm":
        if not isinstance(raw, MappingABC):
            raise AlarmError("every alarm must be an object")
        required = ("display_name", "namespace", "query", "severity", "metric_compartment_id")
        missing = [name for name in required if not str(raw.get(name) or "").strip()]
        if missing:
            raise AlarmError(f"alarm is missing {', '.join(missing)}")
        return cls(
            display_name=str(raw["display_name"]).strip(),
            namespace=str(raw["namespace"]).strip(),
            query=str(raw["query"]).strip(),
            severity=str(raw["severity"]).strip().upper(),
            metric_compartment_id=str(raw["metric_compartment_id"]).strip(),
            destinations=tuple(str(value) for value in raw.get("destinations") or []),
            is_enabled=bool(raw.get("is_enabled", True)),
            pending_duration=str(raw.get("pending_duration") or ""),
            message_format=str(raw.get("message_format") or "ONS_OPTIMIZED_MESSAGE").strip().upper(),
            body=str(raw.get("body") or ""),
        )


@dataclass(frozen=True)
class Topic:
    id: str
    name: str

    @classmethod
    def from_dict(cls, raw: object) -> "Topic":
        if not isinstance(raw, MappingABC) or not raw.get("id") or not raw.get("name"):
            raise AlarmError("a topic needs an id and a name")
        return cls(id=str(raw["id"]), name=str(raw["name"]))


@dataclass(frozen=True)
class AlarmSet:
    alarms: tuple[Alarm, ...] = ()
    topics: tuple[Topic, ...] = field(default_factory=tuple)

    def topic(self, topic_id: str) -> Topic | None:
        for topic in self.topics:
            if topic.id == topic_id:
                return topic
        return None

    @classmethod
    def from_dict(cls, raw: object) -> "AlarmSet":
        if not isinstance(raw, MappingABC):
            raise AlarmError("the document must be a JSON object")
        raw_alarms = raw.get("alarms")
        if not isinstance(raw_alarms, (list, tuple)) or not raw_alarms:
            raise AlarmError("the document needs a non-empty alarms list")
        return cls(
            alarms=tuple(Alarm.from_dict(entry) for entry in raw_alarms),
            topics=tuple(Topic.from_dict(entry) for entry in raw.get("topics") or []),
        )


@dataclass(frozen=True)
class Finding:
    code: str
    severity: str
    detail: str
    subject: str


def load_alarm_set(path: str | Path) -> AlarmSet:
    try:
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise AlarmError(f"alarm document not found: {path}") from exc
    except json.JSONDecodeError as exc:
        raise AlarmError(f"alarm document is not valid JSON: {exc}") from exc
    return AlarmSet.from_dict(raw)
