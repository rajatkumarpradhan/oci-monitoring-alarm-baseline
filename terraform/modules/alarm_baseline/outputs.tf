output "alarm_id" {
  description = "OCID of the alarm."
  value       = oci_monitoring_alarm.this.id
}

output "alarm_query" {
  description = "Query the alarm evaluates."
  value       = oci_monitoring_alarm.this.query
}

output "alarm_severity" {
  description = "Severity of the alarm."
  value       = oci_monitoring_alarm.this.severity
}

output "alarm_pending_duration" {
  description = "How long the condition must hold before the alarm fires."
  value       = oci_monitoring_alarm.this.pending_duration
}

output "topic_id" {
  description = "OCID of the notification topic."
  value       = oci_ons_notification_topic.this.id
}

output "metric_compartment_id" {
  description = "Compartment whose metrics are evaluated."
  value       = local.metric_compartment
}
