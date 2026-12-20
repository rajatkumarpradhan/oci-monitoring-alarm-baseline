variable "compartment_id" {
  description = "Compartment that owns the alarm and the notification topic."
  type        = string

  validation {
    condition     = can(regex("^ocid1\\.compartment\\.", var.compartment_id))
    error_message = "compartment_id must be a compartment OCID."
  }
}

variable "metric_compartment_id" {
  description = "Compartment whose metrics the alarm evaluates. Empty means the alarm compartment."
  type        = string
  default     = ""

  validation {
    condition     = var.metric_compartment_id == "" || can(regex("^ocid1\\.compartment\\.", var.metric_compartment_id))
    error_message = "metric_compartment_id must be empty or a compartment OCID."
  }
}

variable "topic_name" {
  description = "Notification topic the alarm publishes to."
  type        = string
  default     = "platform-oncall"
}

variable "alarm_display_name" {
  description = "Alarm name."
  type        = string
  default     = "app-cpu-high"
}

variable "namespace" {
  description = "Metric namespace."
  type        = string
  default     = "oci_computeagent"

  validation {
    condition     = can(regex("^oci_[a-z0-9_]+$", var.namespace))
    error_message = "namespace must look like an OCI metric namespace such as oci_computeagent."
  }
}

variable "metric_name" {
  description = "Metric to evaluate."
  type        = string
  default     = "CpuUtilization"

  validation {
    condition     = can(regex("^[A-Za-z][A-Za-z0-9_.]*$", var.metric_name))
    error_message = "metric_name must be a metric name such as CpuUtilization."
  }
}

variable "interval" {
  description = "Rolling window for the statistic, such as 5m or 1h."
  type        = string
  default     = "5m"

  validation {
    condition     = can(regex("^[0-9]+[mhd]$", var.interval))
    error_message = "interval must look like 5m, 30m or 1h."
  }
}

variable "statistic" {
  description = "Statistic to apply over the window."
  type        = string
  default     = "mean"

  validation {
    condition     = contains(["mean", "max", "min", "sum", "count", "rate"], var.statistic)
    error_message = "statistic must be mean, max, min, sum, count or rate."
  }
}

variable "operator" {
  description = "Comparison operator."
  type        = string
  default     = ">"

  validation {
    condition     = contains([">", ">=", "<", "<="], var.operator)
    error_message = "operator must be >, >=, < or <=."
  }
}

variable "threshold" {
  description = "Threshold the statistic is compared against."
  type        = number
  default     = 85
}

variable "severity" {
  description = "Alarm severity."
  type        = string
  default     = "CRITICAL"

  validation {
    condition     = contains(["CRITICAL", "ERROR", "WARNING", "INFO"], var.severity)
    error_message = "severity must be CRITICAL, ERROR, WARNING or INFO."
  }
}

variable "pending_duration" {
  description = "How long the condition must hold before the alarm fires, as an ISO 8601 duration. Required for CRITICAL."
  type        = string
  default     = "PT5M"

  validation {
    condition     = can(regex("^PT[0-9]+[MSH]$", var.pending_duration))
    error_message = "pending_duration must look like PT5M or PT1H."
  }
}

variable "body" {
  description = "Notification body."
  type        = string
  default     = "The metric crossed its threshold."

  validation {
    condition     = length(trimspace(var.body)) > 0
    error_message = "body must not be empty; an alarm without context is not actionable."
  }
}

variable "freeform_tags" {
  description = "Free-form tags applied to every resource."
  type        = map(string)
  default     = {}
}
