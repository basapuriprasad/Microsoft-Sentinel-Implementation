variable "subscription_id" {
  type        = string
  description = "Approved target subscription."
  validation {
    condition     = can(regex("^[0-9a-fA-F-]{36}$", var.subscription_id)) && var.subscription_id != "00000000-0000-0000-0000-000000000000"
    error_message = "Supply the approved real subscription UUID."
  }
}

variable "environment" {
  type = string
  validation {
    condition     = contains(["dev", "prod"], var.environment)
    error_message = "Choose dev or prod."
  }
}

variable "location" {
  type = string
}

variable "name_prefix" {
  type = string
  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{2,30}$", var.name_prefix))
    error_message = "Use a short unique lowercase prefix."
  }
}

variable "retention_days" {
  type    = number
  default = 90
  validation {
    condition     = var.retention_days >= 30 && var.retention_days <= 730 && floor(var.retention_days) == var.retention_days
    error_message = "Choose approved Analytics workspace retention, 30–730 whole days."
  }
}

variable "enable_activity_export" {
  type    = bool
  default = false
}

variable "enable_analytics_rules" {
  type    = bool
  default = false
}

variable "linux_machine_ids" {
  type        = map(string)
  default     = {}
  description = "Stable aliases to existing approved Linux AMA VM/Arc resource IDs."
  validation {
    condition = alltrue([
      for id in values(var.linux_machine_ids) :
      can(regex("(?i)^/subscriptions/[0-9a-f-]{36}/resourceGroups/[^/]+/providers/(Microsoft.Compute/virtualMachines|Microsoft.HybridCompute/machines)/[^/]+$", id))
    ]) && length(distinct([for id in values(var.linux_machine_ids) : lower(id)])) == length(var.linux_machine_ids)
    error_message = "Use unique VM or Arc resource IDs."
  }
}

variable "reader_group_ids" {
  type        = set(string)
  default     = []
  description = "Reviewed Entra security group object IDs, not application IDs."
  validation {
    condition     = alltrue([for id in var.reader_group_ids : can(regex("^[0-9a-fA-F-]{36}$", id))])
    error_message = "Supply valid group object IDs."
  }
}

variable "tags" {
  type    = map(string)
  default = {}
}
