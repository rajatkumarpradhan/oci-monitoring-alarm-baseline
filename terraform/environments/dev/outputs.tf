output "alarm_query" {
  description = "Query the alarm evaluates."
  value       = module.alarm_baseline.alarm_query
}

output "alarm_severity" {
  description = "Severity of the alarm."
  value       = module.alarm_baseline.alarm_severity
}

output "alarm_pending_duration" {
  description = "How long the condition must hold before the alarm fires."
  value       = module.alarm_baseline.alarm_pending_duration
}

output "topic_id" {
  description = "OCID of the notification topic."
  value       = module.alarm_baseline.topic_id
}
