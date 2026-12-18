resource "azurerm_resource_group" "security" {
  name     = "rg-${var.prefix}-security"
  location = var.location
  tags     = var.tags
}

resource "azurerm_log_analytics_workspace" "security" {
  name                       = "law-${var.prefix}-security"
  resource_group_name        = azurerm_resource_group.security.name
  location                   = azurerm_resource_group.security.location
  sku                        = "PerGB2018"
  retention_in_days          = var.retention_days
  daily_quota_gb             = -1
  local_authentication_enabled = false
  allow_resource_only_permissions = false
  tags                       = var.tags

  lifecycle {
    prevent_destroy = true
  }
}

resource "azurerm_sentinel_log_analytics_workspace_onboarding" "security" {
  workspace_id = azurerm_log_analytics_workspace.security.id

  lifecycle {
    prevent_destroy = true
  }
}

output "resource_group_name" {
  value = azurerm_resource_group.security.name
}

output "resource_group_id" {
  value = azurerm_resource_group.security.id
}

output "workspace_id" {
  value = azurerm_log_analytics_workspace.security.id
}
