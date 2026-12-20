# Alarm rules

An alarm is only useful if it fires for a real condition, reaches a person, and
says something that person can act on. The audit checks each of those.

| Code | Severity | What it catches |
| --- | --- | --- |
| `MALFORMED_QUERY` | high | A query that does not match `Metric[interval].statistic() <op> threshold`. |
| `QUERY_WITHOUT_COMPARISON` | high | A query with no comparison operator, which can never be true. |
| `MISSING_PENDING_DURATION_ON_CRITICAL` | high | A CRITICAL alarm with no `pending_duration`, so one noisy data point pages someone. |
| `NO_DESTINATIONS` | high | No destination topic, so a firing alarm notifies nobody. |
| `UNKNOWN_TOPIC` | high | A destination that is not one of the topics in the document. |
| `UNKNOWN_SEVERITY` | high | A severity outside `CRITICAL`, `ERROR`, `WARNING`, `INFO`. |
| `MISSING_METRIC_COMPARTMENT` | high | No metric compartment, so there are no metrics to evaluate. |
| `ALARM_DISABLED` | medium | A disabled alarm: the condition it describes is unmonitored. |
| `UNKNOWN_NAMESPACE` | medium | A namespace outside the known metric namespace list. |
| `DUPLICATE_ALARM` | medium | The same namespace and query used by two alarms, so one condition fires twice. |
| `UNKNOWN_MESSAGE_FORMAT` | low | A message format other than `ONS_RAW_MESSAGE` or `ONS_OPTIMIZED_MESSAGE`. |
| `EMPTY_NOTIFICATION_BODY` | low | No body, so the notification arrives with no context. |

## Query shape

The audit parses the query rather than trusting it:

```
CpuUtilization[5m].mean() > 85
CpuUtilization[5m].mean(resourceId) > 90
StoredBytes[1h].max() > 500000000000
```

The metric name, the rolling window, the statistic, an optional grouping
dimension, the operator and the threshold are all required. A query that omits
the comparison, or that was pasted in without the window, is reported rather
than deployed.

## Severity and the exit code

`0` when nothing critical or high was found, `1` when something was, `2` when
the document cannot be read. Medium and low findings are reported without
failing the run, so a team can adopt the checks without a flag day.

## Document shape

```json
{
  "topics": [{ "id": "ocid1.onstopic.oc1..oncall", "name": "platform-oncall" }],
  "alarms": [
    {
      "display_name": "app-cpu-high",
      "namespace": "oci_computeagent",
      "query": "CpuUtilization[5m].mean() > 85",
      "severity": "CRITICAL",
      "metric_compartment_id": "ocid1.compartment.oc1..prod",
      "destinations": ["ocid1.onstopic.oc1..oncall"],
      "is_enabled": true,
      "pending_duration": "PT5M",
      "message_format": "ONS_OPTIMIZED_MESSAGE",
      "body": "CPU above 85% for 5 minutes on the app tier."
    }
  ]
}
```

This is the same shape the Terraform builds from variables, so a finding maps
onto one variable change.
