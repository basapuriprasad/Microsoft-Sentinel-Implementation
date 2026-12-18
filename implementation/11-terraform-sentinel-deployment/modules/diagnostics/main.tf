resource "azurerm_monitor_diagnostic_setting" "activity" {
  count                      = var.enable_activity_export ? 1 : 0
  name                       = "diag-${var.prefix}-activity"
  target_resource_id         = "/subscriptions/${var.subscription_id}"
  log_analytics_workspace_id = var.workspace_id

  dynamic "enabled_log" {
    for_each = toset(["Administrative", "Security", "ServiceHealth", "Alert", "Recommendation", "Policy", "Autoscale", "ResourceHealth"])
    content {
      category = enabled_log.value
    }
  }
}
