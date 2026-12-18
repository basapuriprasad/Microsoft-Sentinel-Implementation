resource "azurerm_role_assignment" "sentinel_reader" {
  for_each             = var.reader_group_ids
  scope                = var.scope
  role_definition_name = "Microsoft Sentinel Reader"
  principal_id         = each.value
  principal_type       = "Group"
}
