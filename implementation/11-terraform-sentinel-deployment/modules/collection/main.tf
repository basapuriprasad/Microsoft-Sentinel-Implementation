resource "azurerm_monitor_data_collection_rule" "linux" {
  name                = "dcr-${var.prefix}-linux"
  resource_group_name = var.resource_group_name
  location            = var.location
  kind                = "Linux"
  tags                = var.tags

  destinations {
    log_analytics {
      name                  = "security"
      workspace_resource_id = var.workspace_id
    }
  }

  data_flow {
    streams      = ["Microsoft-Syslog"]
    destinations = ["security"]
  }

  data_sources {
    syslog {
      name           = "auth"
      streams        = ["Microsoft-Syslog"]
      facility_names = ["auth", "authpriv"]
      log_levels     = ["Info", "Notice", "Warning", "Error", "Critical", "Alert", "Emergency"]
    }
  }
}

resource "azurerm_monitor_data_collection_rule_association" "linux" {
  for_each                = var.linux_machine_ids
  name                    = "dcra-${var.prefix}-linux"
  target_resource_id      = each.value
  data_collection_rule_id = azurerm_monitor_data_collection_rule.linux.id
  description             = "Approved Linux authentication telemetry."
}

output "dcr_id" {
  value = azurerm_monitor_data_collection_rule.linux.id
}
