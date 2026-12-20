"""Tests for the alarm definition checks."""

import copy
import os
import unittest

from alarms.checks import (
    ALARM_DISABLED,
    DUPLICATE_ALARM,
    EMPTY_BODY,
    MALFORMED_QUERY,
    MISSING_PENDING_DURATION,
    NO_DESTINATIONS,
    UNKNOWN_MESSAGE_FORMAT,
    UNKNOWN_NAMESPACE,
    UNKNOWN_SEVERITY,
    UNKNOWN_TOPIC,
    audit,
)
from alarms.model import Alarm, AlarmError, AlarmSet, load_alarm_set

HERE = os.path.dirname(os.path.abspath(__file__))
SAMPLES = os.path.join(HERE, "..", "samples")

BASE = {
    "topics": [{"id": "t1", "name": "oncall"}],
    "alarms": [
        {
            "display_name": "cpu-high",
            "namespace": "oci_computeagent",
            "query": "CpuUtilization[5m].mean() > 85",
            "severity": "CRITICAL",
            "metric_compartment_id": "c-prod",
            "destinations": ["t1"],
            "is_enabled": True,
            "pending_duration": "PT5M",
            "message_format": "ONS_OPTIMIZED_MESSAGE",
            "body": "CPU high.",
        }
    ],
}


def alarm_set(**overrides):
    raw = copy.deepcopy(BASE)
    raw.update(overrides)
    return AlarmSet.from_dict(raw)


def alarm(**overrides):
    raw = copy.deepcopy(BASE["alarms"][0])
    raw.update(overrides)
    return AlarmSet.from_dict({"topics": BASE["topics"], "alarms": [raw]})


def codes(report):
    return sorted(report.codes())


class CleanSetTest(unittest.TestCase):
    def test_a_complete_alarm_set_is_clean(self):
        self.assertEqual(audit(alarm_set()).findings, ())

    def test_the_sample_set_is_clean(self):
        report = audit(load_alarm_set(os.path.join(SAMPLES, "alarms.json")))
        self.assertEqual(report.findings, ())
        self.assertFalse(report.blocking)

    def test_the_broken_sample_reports_ten_findings(self):
        report = audit(load_alarm_set(os.path.join(SAMPLES, "alarms-broken.json")))
        self.assertEqual(len(report.findings), 10)
        self.assertEqual(report.severity_counts()["high"], 5)
        self.assertTrue(report.blocking)


class AlarmRuleTest(unittest.TestCase):
    def test_unknown_severity(self):
        report = audit(alarm(severity="URGENT"))
        self.assertIn(UNKNOWN_SEVERITY, report.codes())

    def test_unknown_namespace(self):
        report = audit(alarm(namespace="oci_quantum"))
        self.assertEqual(codes(report), [UNKNOWN_NAMESPACE])

    def test_no_destinations(self):
        report = audit(alarm(destinations=[]))
        self.assertEqual(codes(report), [NO_DESTINATIONS])

    def test_unknown_topic(self):
        report = audit(alarm(destinations=["t-missing"]))
        self.assertEqual(codes(report), [UNKNOWN_TOPIC])

    def test_disabled_alarm(self):
        report = audit(alarm(is_enabled=False))
        self.assertEqual(codes(report), [ALARM_DISABLED])

    def test_critical_alarm_needs_a_pending_duration(self):
        report = audit(alarm(pending_duration=""))
        self.assertEqual(codes(report), [MISSING_PENDING_DURATION])

    def test_warning_alarm_does_not_need_a_pending_duration(self):
        report = audit(alarm(severity="WARNING", pending_duration=""))
        self.assertEqual(report.findings, ())

    def test_malformed_query(self):
        report = audit(alarm(query="CpuUtilization high"))
        self.assertEqual(codes(report), [MALFORMED_QUERY])

    def test_a_query_without_a_comparison_is_malformed(self):
        report = audit(alarm(query="CpuUtilization[5m].mean() 85"))
        self.assertEqual(codes(report), [MALFORMED_QUERY])

    def test_a_grouped_query_is_accepted(self):
        report = audit(alarm(query="CpuUtilization[5m].mean(resourceId) > 90"))
        self.assertEqual(report.findings, ())

    def test_unknown_message_format(self):
        report = audit(alarm(message_format="PLAIN_TEXT"))
        self.assertEqual(codes(report), [UNKNOWN_MESSAGE_FORMAT])

    def test_empty_body(self):
        report = audit(alarm(body="  "))
        self.assertEqual(codes(report), [EMPTY_BODY])

    def test_duplicate_query_across_alarms(self):
        first = copy.deepcopy(BASE["alarms"][0])
        second = copy.deepcopy(BASE["alarms"][0])
        second["display_name"] = "cpu-high-copy"
        second["severity"] = "WARNING"
        report = audit(AlarmSet.from_dict({"topics": BASE["topics"], "alarms": [first, second]}))
        self.assertEqual(codes(report), [DUPLICATE_ALARM])

    def test_the_same_query_in_another_namespace_is_not_a_duplicate(self):
        first = copy.deepcopy(BASE["alarms"][0])
        second = copy.deepcopy(BASE["alarms"][0])
        second["display_name"] = "cpu-high-lb"
        second["namespace"] = "oci_lbaas"
        report = audit(AlarmSet.from_dict({"topics": BASE["topics"], "alarms": [first, second]}))
        self.assertEqual(report.findings, ())


class LoaderTest(unittest.TestCase):
    def test_missing_file(self):
        with self.assertRaises(AlarmError):
            load_alarm_set("/nonexistent/alarms.json")

    def test_empty_alarm_list_is_rejected(self):
        with self.assertRaises(AlarmError):
            AlarmSet.from_dict({"alarms": []})

    def test_alarm_without_a_query(self):
        with self.assertRaises(AlarmError):
            Alarm.from_dict({"display_name": "x", "namespace": "oci_vcn", "severity": "INFO", "metric_compartment_id": "c"})

    def test_topic_without_a_name(self):
        with self.assertRaises(AlarmError):
            AlarmSet.from_dict({"alarms": [BASE["alarms"][0]], "topics": [{"id": "t1"}]})

    def test_severity_is_normalised(self):
        self.assertEqual(Alarm.from_dict({**BASE["alarms"][0], "severity": "critical"}).severity, "CRITICAL")


if __name__ == "__main__":
    unittest.main()
