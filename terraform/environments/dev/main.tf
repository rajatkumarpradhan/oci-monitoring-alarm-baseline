module "alarm_baseline" {
  source = "../../modules/alarm_baseline"

  compartment_id     = var.compartment_id
  topic_name         = var.topic_name
  alarm_display_name = var.alarm_display_name
  namespace          = var.namespace
  metric_name        = var.metric_name
  interval           = var.interval
  statistic          = var.statistic
  threshold          = var.threshold
  severity           = var.severity
  pending_duration   = var.pending_duration
}
