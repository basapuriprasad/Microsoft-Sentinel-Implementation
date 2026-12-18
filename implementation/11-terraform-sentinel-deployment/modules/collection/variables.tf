variable "prefix" {
  type = string
}

variable "location" {
  type = string
}

variable "resource_group_name" {
  type = string
}

variable "workspace_id" {
  type = string
}

variable "linux_machine_ids" {
  type = map(string)
}

variable "tags" {
  type = map(string)
}
