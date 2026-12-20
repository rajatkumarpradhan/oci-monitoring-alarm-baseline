# Unit tests for the alarm baseline module. The provider is mocked, so the
# tests plan the resources and assert on planned values without credentials.
mock_provider "oci" {}

variables {
  tenancy_ocid   = "ocid1.tenancy.oc1..aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
  region         = "ap-mumbai-1"
  compartment_id = "ocid1.compartment.oc1..aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
}

run "plans_a_critical_cpu_alarm" {
  command = plan

  assert {
    condition     = module.alarm_baseline.alarm_query == "CpuUtilization[5m].mean() > 85"
    error_message = "the query should be assembled from the configured metric, window, statistic and threshold."
  }

  assert {
    condition     = module.alarm_baseline.alarm_severity == "CRITICAL"
    error_message = "the alarm should carry the configured severity."
  }

  assert {
    condition     = module.alarm_baseline.alarm_pending_duration == "PT5M"
    error_message = "a critical alarm must keep its pending duration."
  }
}

run "honours_a_different_metric" {
  command = plan

  variables {
    namespace        = "oci_objectstorage"
    metric_name      = "StoredBytes"
    interval         = "1h"
    statistic        = "max"
    threshold        = 500000000000
    severity         = "WARNING"
    pending_duration = "PT30M"
  }

  assert {
    condition     = module.alarm_baseline.alarm_query == "StoredBytes[1h].max() > 500000000000"
    error_message = "the query should follow the configured metric and statistic."
  }
}

run "rejects_an_unknown_severity" {
  command = plan

  variables {
    severity = "URGENT"
  }

  expect_failures = [var.severity]
}

run "rejects_a_bad_interval" {
  command = plan

  variables {
    interval = "5 minutes"
  }

  expect_failures = [var.interval]
}
