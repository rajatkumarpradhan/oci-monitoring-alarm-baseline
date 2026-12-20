# OCI Monitoring alarm baseline

Validates a set of Monitoring alarm definitions before they are deployed, and
provides the Terraform that creates one: a notification topic and an alarm whose
query is assembled from the metric, window, statistic, operator and threshold.

An alarm that never fires is worse than no alarm, because someone is relying on
it. The usual causes are dull: a query without a comparison, a critical alarm
with no pending duration that pages on one bad data point, a destination topic
that was renamed, or two alarms on the same condition so the on-call channel
gets the same page twice.

## What it does

- Parses every query against the `Metric[window].statistic() <op> threshold`
  form instead of trusting the string.
- Checks that a critical alarm has a pending duration, that every destination
  topic exists in the document, and that a disabled alarm is called out.
- Catches duplicate alarms on the same namespace and query.
- Reports twelve finding types across four severities and fails the run on
  critical or high findings only.

## Quick start

```bash
python3 -m alarms.cli samples/alarms.json
python3 -m alarms.cli samples/alarms-broken.json --format json
```

The clean sample reports `findings 0` and exits `0`. The deliberately broken
sample reports 10 findings (high 5, medium 3, low 2) and exits `1`.

## Terraform

`terraform/modules/alarm_baseline` creates the ONS topic and the alarm. The
query is built as `"${metric}[${interval}].${statistic}() ${operator} ${threshold}"`,
so the alarm in the tenancy matches the query the audit validated. The module
validates its own contract: the namespace must look like `oci_*`, the interval
like `5m`/`1h`, the statistic from the supported list, the severity from the
four OCI severities, the pending duration as an ISO 8601 duration, and a
non-empty body.

## Tests

```bash
python3 -m unittest discover -s tests -v     # 26 tests
cd terraform/environments/dev
terraform init -backend=false
terraform test                                # 4 runs, 4 assertions, 2 expected failures
```

The Python suite covers the query parser, every finding type, duplicates across
namespaces, the loader's error paths and the CLI's exit codes. The Terraform
tests plan against `mock_provider "oci"` and assert the assembled query matches
the configured metric and statistic.

## Deployment status

**Not deployed.** No alarm or topic has been created in a live tenancy, and no
alarm in `samples/` is running anywhere. The Terraform has been through
`terraform fmt -check`, `terraform validate` and `terraform test` with a mocked
provider only. A real deployment needs a tenancy OCID, a compartment with
metrics, a confirmed subscription on the topic, and permissions to create
alarms, none of which are configured here.

## Layout

```
alarms/            alarm model, query parser and checks, CLI
samples/           one clean and one deliberately broken alarm set
docs/              rule reference and document shape
terraform/modules/ topic and alarm with an assembled query
terraform/environments/dev  environment plus mocked tests
tests/             unittest suite
```
