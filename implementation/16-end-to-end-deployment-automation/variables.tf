variable "tenant_id" {
  type = string
}
variable "subscription_id" {
  type = string
}
variable "environment" {
  type = string
}
variable "name_prefix" {
  type = string
}
variable "location" {
  type = string
}
variable "retention_days" {
  type = number
}
variable "activity_export" {
  type    = bool
  default = false
}
variable "linux_collection" {
  type    = bool
  default = false
}
variable "analytics_create" {
  type    = bool
  default = false
}
variable "analytics_enable" {
  type    = bool
  default = false
}
variable "linux_machine_ids" {
  type    = map(string)
  default = {}
}
variable "reader_group_ids" {
  type    = set(string)
  default = []
}
