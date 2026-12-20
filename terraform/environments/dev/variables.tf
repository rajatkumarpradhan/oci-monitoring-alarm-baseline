variable "tenancy_ocid" {
  description = "Tenancy OCID used to authenticate the provider."
  type        = string

  validation {
    condition     = can(regex("^ocid1\\.tenancy\\.", var.tenancy_ocid))
    error_message = "tenancy_ocid must be an OCI tenancy OCID."
  }
}

variable "region" {
  description = "Region of the alarm."
  type        = string
  default     = "ap-mumbai-1"
}

variable "compartment_id" {
  description = "Compartment that owns the alarm and topic."
  type        = string

  validation {
    condition     = can(regex("^ocid1\\.compartment\\.", var.compartment_id))
    error_message = "compartment_id must be a compartment OCID."
  }
}

variable "topic_name" {
  description = "Notification topic name."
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
}

variable "metric_name" {
  description = "Metric to evaluate."
  type        = string
  default     = "CpuUtilization"
}

variable "interval" {
  description = "Rolling window, such as 5m."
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
  description = "How long the condition must hold before the alarm fires."
  type        = string
  default     = "PT5M"

  validation {
    condition     = can(regex("^PT[0-9]+[MSH]$", var.pending_duration))
    error_message = "pending_duration must look like PT5M or PT1H."
  }
}
