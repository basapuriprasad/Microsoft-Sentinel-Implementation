locals {
  prefix = "${var.name_prefix}-${var.environment}"
  tags   = merge(var.tags, { Environment = var.environment, ManagedBy = "Terraform" })
}

module "foundation" {
  source         = "./modules/foundation"
  prefix         = local.prefix
  location       = var.location
  retention_days = var.retention_days
  tags           = local.tags
}

module "collection" {
  source               = "./modules/collection"
  prefix               = local.prefix
  location             = var.location
  resource_group_name  = module.foundation.resource_group_name
  workspace_id         = module.foundation.workspace_id
  linux_machine_ids    = var.linux_machine_ids
  tags                 = local.tags
}

module "diagnostics" {
  source                 = "./modules/diagnostics"
  prefix                 = local.prefix
  subscription_id        = var.subscription_id
  workspace_id           = module.foundation.workspace_id
  enable_activity_export = var.enable_activity_export
}

module "access" {
  source           = "./modules/access"
  scope            = module.foundation.resource_group_id
  reader_group_ids = var.reader_group_ids
}

module "analytics" {
  source                 = "./modules/analytics"
  workspace_id           = module.foundation.workspace_id
  enable_analytics_rules = var.enable_analytics_rules
  depends_on             = [module.foundation, module.diagnostics]
}
