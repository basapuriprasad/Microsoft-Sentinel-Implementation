variable "prefix" {
  type = string
}

variable "location" {
  type = string
}

variable "retention_days" {
  type = number
}

variable "tags" {
  type = map(string)
}
