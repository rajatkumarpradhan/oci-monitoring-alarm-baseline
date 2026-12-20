locals {
  metric_compartment = var.metric_compartment_id != "" ? var.metric_compartment_id : var.compartment_id
  query              = "${var.metric_name}[${var.interval}].${var.statistic}() ${var.operator} ${var.threshold}"
}

resource "oci_ons_notification_topic" "this" {
  compartment_id = var.compartment_id
  name           = var.topic_name
  description    = "Destination for the ${var.alarm_display_name} alarm."
  freeform_tags  = var.freeform_tags
}

resource "oci_monitoring_alarm" "this" {
  compartment_id        = var.compartment_id
  display_name          = var.alarm_display_name
  metric_compartment_id = local.metric_compartment
  namespace             = var.namespace
  query                 = local.query
  severity              = var.severity
  pending_duration      = var.pending_duration
  body                  = var.body
  message_format        = "ONS_OPTIMIZED_MESSAGE"
  destinations          = [oci_ons_notification_topic.this.id]
  is_enabled            = true
  freeform_tags         = var.freeform_tags
}
