locals {
  rules = {
    "57f4ee7e-c6e2-48a1-96d3-0876a9c5ab10" = {
      display_name = "Azure role assignment changes"
      description  = "Review successful Azure RBAC assignment modifications; not an automatic compromise verdict."
      severity     = "Medium"
      query        = file("${path.module}/queries/role-assignment.kql")
    }
    "d5a0fba6-8278-473c-8d06-976e1c6d8a11" = {
      display_name = "Azure diagnostic settings deleted"
      description  = "Review successful removal of diagnostic settings."
      severity     = "Medium"
      query        = file("${path.module}/queries/diagnostics-deleted.kql")
    }
  }
}

resource "azurerm_sentinel_alert_rule_scheduled" "security" {
  for_each                   = local.rules
  name                       = each.key
  log_analytics_workspace_id = var.workspace_id
  display_name               = each.value.display_name
  description                = each.value.description
  severity                   = each.value.severity
  enabled                    = var.enable_analytics_rules
  query                      = each.value.query
  query_frequency            = "PT15M"
  query_period               = "PT15M"
  trigger_operator           = "GreaterThan"
  trigger_threshold          = 0
}
